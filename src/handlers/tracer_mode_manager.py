"""
Tracer Mode Manager

Manages switching between Tracer and Monitor modes.
Extracted from main_window.py to reduce complexity.
"""

from datetime import datetime
from PyQt6.QtWidgets import QTableWidgetItem
from PyQt6.QtCore import Qt
from collections import defaultdict
from ..ui import table_helpers
from ..models import monitor_group_key


class TracerModeManager:
    """Manages tracer/monitor mode switching"""
    
    def __init__(self, parent_window):
        """
        Initialize tracer mode manager
        
        Args:
            parent_window: Main window instance
        """
        self.parent = parent_window
    
    def toggle_mode(self):
        """Toggle between Tracer and Monitor mode"""
        from ..i18n import t
        
        # Store previous mode
        was_tracer_mode = self.parent.tracer_mode
        self.parent.tracer_mode = not self.parent.tracer_mode
        self.parent.btn_tracer.setChecked(False)
        
        if self.parent.tracer_mode:
            self.parent.btn_tracer.setText(f"📊 {t('btn_monitor')}")
            # Disable Diff button in Tracer mode (diff is Monitor-only)
            if hasattr(self.parent, 'btn_diff'):
                self.parent.btn_diff.setEnabled(False)
                self.parent._diff_was_enabled_before_tracer = bool(
                    self.parent.diff_config.enabled
                )
                if self.parent.diff_config.enabled:
                    self.parent.diff_config.enabled = False
                    self.parent.receive_table_mgr.diff_manager = None
                    self.parent.update_diff_button_state()
        else:
            self.parent.btn_tracer.setText(f"📊 {t('btn_tracer')}")
            # Enable Diff button in Monitor mode; restore diff if it was on before Tracer
            if hasattr(self.parent, 'btn_diff'):
                self.parent.btn_diff.setEnabled(True)
                if getattr(self.parent, '_diff_was_enabled_before_tracer', False):
                    self.parent.diff_config.enabled = True
                    self.parent._apply_diff_config(old_enabled=False)
                    self.parent._diff_was_enabled_before_tracer = False
        
        # If switching TO Tracer mode, disable split-screen
        if self.parent.tracer_mode and self.parent.split_screen_mode:
            self.parent.logger.info("Switching to Tracer mode: disabling split-screen")
            self._disable_split_screen_for_tracer()
        
        # If switching FROM Tracer TO Monitor, restore split-screen if it was active before
        if not self.parent.tracer_mode and was_tracer_mode and hasattr(self.parent, '_split_screen_was_active'):
            if self.parent._split_screen_was_active:
                self.parent.logger.info("Switching to Monitor mode: restoring split-screen")
                self._restore_split_screen_for_monitor()
        
        self.parent.receive_table.setUpdatesEnabled(False)
        try:
            self.parent.receive_table.setRowCount(0)
            self.parent.setup_receive_table()

            # Ensure context menu is connected
            from PyQt6.QtCore import Qt
            self.parent.receive_table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)

            if self.parent.tracer_mode:
                # Tracer mode: only populate if we have recorded messages
                # Don't populate with all received_messages to avoid slowdown
                self._populate_tracer_mode()
            elif getattr(self.parent, 'split_screen_mode', False) and \
                    getattr(self.parent, 'receive_table_left', None) is not None:
                # Split-screen shows two panes; the main table is hidden.
                self.populate_monitor_split()
            else:
                # Monitor mode: populate with all received messages
                self._populate_monitor_mode()
        finally:
            # Never leave the table with updates disabled: an exception here
            # would look like a frozen interface.
            self.parent.receive_table.setUpdatesEnabled(True)

        self.parent.tracer_controls_widget.setVisible(self.parent.tracer_mode)
    
    def _disable_split_screen_for_tracer(self):
        """Disable split-screen when entering Tracer mode"""
        # Store that split-screen was active
        self.parent._split_screen_was_active = True
        
        # Restore single screen view
        self.parent._setup_single_screen_view(reload=False)
        self.parent.split_screen_mode = False
    
    def _restore_split_screen_for_monitor(self):
        """Restore split-screen when returning to Monitor mode"""
        if self.parent.can_bus_manager and len(self.parent.can_bus_manager.get_bus_names()) >= 2:
            # Re-enable split-screen with previous channels
            self.parent.split_screen_mode = True
            self.parent._setup_split_screen_view(reload=False)
            self.parent._split_screen_was_active = False
    
    def _populate_tracer_mode(self):
        """Populate table in tracer mode - shows recorded messages only"""
        recorded_messages = self.parent.recording_mgr.get_recorded_messages()
        
        self.parent.logger.info(f"Populating Tracer mode with {len(recorded_messages)} recorded messages")
        
        if len(recorded_messages) == 0:
            return

        # Respect the ring-buffer limit and keep recorded indexes for playback.
        manager = self.parent.receive_table_mgr
        limit = getattr(manager, 'max_tracer_rows', 0) or 0
        start_index = 0
        if limit and len(recorded_messages) > limit:
            start_index = len(recorded_messages) - limit
            recorded_messages = recorded_messages[start_index:]

        manager.repopulate_tracer(
            self.parent.receive_table, recorded_messages, start_index=start_index
        )
    
    def _collect_monitor_rows(self, messages):
        """Group messages into Monitor rows and rebuild the counters."""
        id_data = {}
        for msg in messages:
            if not self.parent.message_passes_filter(msg):
                continue

            counter_key = monitor_group_key(msg)
            self.parent.message_counters[counter_key] += 1
            count = self.parent.message_counters[counter_key]

            period_str = ""
            last_ts = self.parent.message_last_timestamp.get(counter_key)
            if last_ts is not None:
                period_str = f"{int((msg.timestamp - last_ts) * 1000)}"
            self.parent.message_last_timestamp[counter_key] = msg.timestamp

            id_data[counter_key] = {
                'msg': msg,
                'count': count,
                'period': period_str,
            }
        return id_data

    def _render_monitor_rows(self, table, id_data):
        """Fill a Monitor table with pre-grouped rows (no per-message work)."""
        if table is None:
            return

        table.setRowCount(len(id_data))
        # Keys already sort as ID -> source -> Classical/FD/FD+BRS.
        for row_idx, ((can_id, source, is_fd, brs), data) in enumerate(sorted(id_data.items())):
            msg = data['msg']
            count = data['count']
            period_str = data['period']

            pid_str = f"0x{can_id:03X}"
            data_str = " ".join([f"{b:02X}" for b in msg.data])
            ascii_str = msg.to_ascii()

            # Monitor mode columns: ID, Count, Channel, PID, DLC, Data, Period,
            # ASCII, Comment, FD, BRS
            table_helpers.set_centered_item(table, row_idx, 0, str(row_idx + 1))  # ID (sequential)
            table_helpers.set_centered_item(table, row_idx, 1, str(count))        # Count
            table_helpers.set_centered_item(table, row_idx, 2, source)            # Channel
            table.setItem(row_idx, 3, QTableWidgetItem(pid_str))                  # PID
            table_helpers.set_centered_item(table, row_idx, 4, str(msg.dlc))      # DLC
            table.setItem(row_idx, 5, QTableWidgetItem(data_str))                 # Data
            table_helpers.set_centered_item(table, row_idx, 6, period_str)        # Period
            table.setItem(row_idx, 7, QTableWidgetItem(ascii_str))                # ASCII
            table.setItem(row_idx, 8, QTableWidgetItem(msg.comment))              # Comment
            # The flags define the row, so they never change while it lives.
            table_helpers.set_centered_item(table, row_idx, 9, "✓" if is_fd else "")   # FD
            table_helpers.set_centered_item(table, row_idx, 10, "✓" if brs else "")    # BRS

        manager = getattr(self.parent, 'receive_table_mgr', None)
        if manager is not None:
            manager.reset_index(table)

    def _populate_monitor_mode(self):
        """Populate table in monitor mode - preserves all received messages"""
        # Clear counters to recalculate from scratch
        self.parent.message_counters.clear()
        self.parent.message_last_timestamp.clear()
        
        total_messages = len(self.parent.received_messages)
        
        self.parent.logger.info(f"Populating Monitor mode with {total_messages} received messages")
        
        if total_messages == 0:
            return
        
        id_data = self._collect_monitor_rows(self.parent.received_messages)
        self._render_monitor_rows(self.parent.receive_table, id_data)

    def populate_monitor_split(self):
        """Populate both split-screen tables from the received messages."""
        self.parent.message_counters.clear()
        self.parent.message_last_timestamp.clear()

        left = getattr(self.parent, 'receive_table_left', None)
        right = getattr(self.parent, 'receive_table_right', None)
        if left is None or right is None:
            return

        total_messages = len(self.parent.received_messages)
        self.parent.logger.info(
            f"Populating Monitor split-screen with {total_messages} received messages"
        )
        if total_messages == 0:
            left.setRowCount(0)
            right.setRowCount(0)
            return

        id_data = self._collect_monitor_rows(self.parent.received_messages)
        left_ch = self.parent.split_screen_left_channel
        right_ch = self.parent.split_screen_right_channel
        self._render_monitor_rows(
            left, {k: v for k, v in id_data.items() if k[1] == left_ch}
        )
        self._render_monitor_rows(
            right, {k: v for k, v in id_data.items() if k[1] == right_ch}
        )

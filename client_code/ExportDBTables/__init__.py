from ._anvil_designer import ExportDBTablesTemplate
from anvil import *
import anvil.server
import anvil.google.auth, anvil.google.drive
from anvil.google.drive import app_files
import anvil.users
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.media


class ExportDBTables(ExportDBTablesTemplate):
  def __init__(self, **properties):
    # Set Form properties and Data Bindings.
    super().__init__(**properties)

    # Any code you write here will run before the form opens.
    
    #self.init_components(**properties)
    self.current_export_id = None

    # Listen for individual checkbox changes bubbled up from row templates
    self.repeating_panel_tables.set_event_handler(
      'x-selection-changed', self._sync_select_all_state
    )

    # Load table list from server
    self.table_items = anvil.server.call('get_exportable_tables')
    self.repeating_panel_tables.items = self.table_items
    self._sync_select_all_state()

  @handle("checkbox_select_all", "change")
  def checkbox_select_all_change(self, **event_args):
    """Toggles every table row to match the 'Select All' checkbox."""
    is_checked = self.checkbox_select_all.checked
    for item in self.table_items:
      item['selected'] = is_checked

    # Re-assign items to re-render all row checkboxes cleanly
    self.repeating_panel_tables.items = self.table_items
    self._update_export_button_state()

  def _sync_select_all_state(self, **event_args):
    """Keeps 'Select All' checked only when every table is selected."""
    all_selected = len(self.table_items) > 0 and all(
      item['selected'] for item in self.table_items
    )
    self.checkbox_select_all.checked = all_selected
    self._update_export_button_state()

  def _update_export_button_state(self):
    selected_count = sum(1 for item in self.table_items if item['selected'])
    total_count = len(self.table_items)

    if selected_count == 0:
      self.button_export.enabled = False
      self.button_export.text = "Select at least 1 table"
    else:
      self.button_export.enabled = (self.current_export_id is None)
      self.button_export.text = f"Export {selected_count} of {total_count} Tables (.tar.gz)"

  @handle("button_export", "click")
  def button_export_click(self, **event_args):
    selected_names = [item['name'] for item in self.table_items if item['selected']]
    if not selected_names:
      return

    # Lock UI controls while export runs
    self.button_export.enabled = False
    self.checkbox_select_all.enabled = False
    self.label_status.text = "Initializing export..."

    try:
      self.current_export_id = anvil.server.call('start_selected_export', selected_names)
      self.timer_export_poll.interval = 2
    except Exception as e:
      self.label_status.text = f"Could not start export: {e}"
      self._reset_controls()

  @handle("timer_export_poll", "tick")
  def timer_export_poll_tick(self, **event_args):
    if not self.current_export_id:
      self.timer_export_poll.interval = 0
      return

    result = anvil.server.call_s('check_export_status', self.current_export_id)
    self.label_status.text = result['progress']

    if result['status'] == "complete":
      self.timer_export_poll.interval = 0
      anvil.media.download(result['file'])
      anvil.server.call_s('cleanup_export_file', self.current_export_id)
      self._reset_controls()

    elif result['status'] == "failed":
      self.timer_export_poll.interval = 0
      self._reset_controls()

  def _reset_controls(self):
    self.current_export_id = None
    self.checkbox_select_all.enabled = True
    self._update_export_button_state()

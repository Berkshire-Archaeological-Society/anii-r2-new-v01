from ._anvil_designer import ExportTableRowTemplateTemplate
from anvil import *
import anvil.server
import anvil.google.auth, anvil.google.drive
from anvil.google.drive import app_files
import anvil.users
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables


class ExportTableRowTemplate(ExportTableRowTemplateTemplate):
  def __init__(self, **properties):
    # Set Form properties and Data Bindings.
    super().__init__(**properties)
    #self.init_components(**properties)
    self.checkbox_table.text = self.item['label']
    self.checkbox_table.checked = self.item['selected']
    self.label_source.text = f"({self.item['source'].upper()})"

    # Any code you write here will run before the form opens
  @handle("checkbox_table", "change")
  def checkbox_table_change(self, **event_args):
      # Update the underlying dict directly
      self.item['selected'] = self.checkbox_table.checked
      # Notify the parent RepeatingPanel so the master 'Select All' checkbox updates
      self.parent.raise_event('x-selection-changed')

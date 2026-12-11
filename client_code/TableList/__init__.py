from ._anvil_designer import TableListTemplate
from anvil import *
import anvil.google.auth, anvil.google.drive
from anvil.google.drive import app_files
import anvil.users
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
from .. import indeterminate
from anvil.js import get_dom_node, window

# import anvil.google.auth, anvil.google.drive
# from anvil.google.drive import app_files
from .. import FunctionsB
from .. import Global
import anvil.server

class TableList(TableListTemplate):

  def form_show(self, **event_args):
    # Forces the browser to scroll directly to the top of your main form container
    # Target the first component inside the panel instead of the whole panel
    # 1. Align the top-left corner of column_panel_1 to the top-left of the viewport
    get_dom_node(self.column_panel_1).scrollIntoView(
            {"block": "start", "inline": "start"}
        )

    # 2. Reset main browser window scrollbars to top-left (x=0, y=0)
    window.scrollTo(0, 0)

    # 3. Reset Material Design scrollable wrapper (both vertical and horizontal)
    content_panel = window.document.querySelector(".content")
    if content_panel:
      content_panel.scrollTop = 0
      content_panel.scrollLeft = 0
  pass
  
  def __init__(self, site_id, table_name, data_list, action, page_info, **properties):
    # Set Form properties and Data Bindings.
    self.init_components(**properties)
    # Bind the form_show event
    self.set_event_handler("show", self.form_show)

    # make old headers invisible
    #Global.header.visible = False
    #self.column_panel_1.visible = False
    #
    self.repeating_panel_1.set_event_handler('x-selection-change', self.selection_change)
    #
    Global.table_name = table_name

    self.page_info = page_info
    self.site_id = site_id
    self.ws_name.text = Global.current_work_area_name
    if Global.table_name == "qresult":
      #print(Global.work_area[Global.current_work_area_name].keys())
      #print(Global.query_info)
      qname = next((str(item[1]['field'].text) for item in list(Global.query_info) if item[0] == "QueryName"),"")
      qwhat = next((str(item[1]['field'].text) for item in list(Global.query_info) if item[0] == "WhatItDoes"),"")
      if qname == "":
        #print(Global.query_info)
        self.title.text = Global.query_info["QueryName"] + " - " + Global.query_info["WhatItDoes"]        
      else:
        self.title.text = str(qname) + " - " + str(qwhat)
    else:
      #print("Tablelist for table " + Global.table_name)
      self.title.text = anvil.server.call("db_table_comment", Global.table_name)
      
    # Any code you write here will run before the form open
    # Global.site_id is only None when form called from server side (e.g. printing form)
    if Global.site_id is None:
      # initialise some Globals variables for when the function is called from the server side
      Global.print_action = True
      Global.site_id = site_id
      Global.current_work_area_name = "TableList"
      Global.work_area = {}
      Global.work_area[Global.current_work_area_name] = {}
    
    # add table to work_area data structure for Global.current_work_area_name
    Global.work_area[Global.current_work_area_name]["table"] = self.table

    # Extract the columns names from the table_info
    # Frist column if for Select
    # The DESCRIBE result structure is:
    # (Field:, Type:, Null:, Key:, Default:, Extra:)

    # first make column list
    column_list = []
    for column_data in Global.work_area[Global.current_work_area_name]["table_info"]:
      # Select Column name:
      #print(column_data)
      field_name = column_data["COLUMN_NAME"]
      # anvil users table uses different title for columns names (name) compared to the Database (Field)
      #if Global.table_name in ["users","online users"]:
      #  field_name = column_data["name"]
      #  # ignore following columns of the users table
      #  # ignore some columns of system users table and columns with Rtf at the end (only use Txt columns)
      #  if field_name in Global.ignore_users_columns or field_name.endswith("Rtf"):
      #    continue
      #else:
      if field_name in Global.ignore_users_columns or field_name.endswith(Global.RT_extension):
        continue
      column_list.append(field_name)
    # now create the table columns and put them in the work area
    #print(column_list)
    #print("Calling create_table_columns from TableList init")
    FunctionsB.create_table_columns(column_list,Global.work_area[Global.current_work_area_name])
    
    self.table.columns = Global.work_area[Global.current_work_area_name]["table"].columns
    #print(self.table.columns)
    #Set table role to horizontal scroll
    #self.table.role = "horizontal-scroll"
    self.table.role = "compact-grid"
    
    # save TableList self in Global.work_area
    #print("Saving TableList self in Global.work_area structure for "+Global.current_work_area_name)
    Global.work_area[Global.current_work_area_name]["self"] = self

    #self.table_list_refresh()
    FunctionsB.table_list_refresh(self)


  def selection_change(self, **event_args):
    #
    #print("selection_change in TableList")
    #rows = [row for row in self.repeating_panel_1.get_components()]
    rows = [row for row in Global.work_area[Global.current_work_area_name]["self"].repeating_panel_1.get_components()]
    any_checked = any(row.btn_select.checked for row in rows)
    all_checked = all(row.btn_select.checked for row in rows)

    #indeterminate_value = not all_checked and any_checked
    #print("selection_change in TableList: indeterminate = ",indeterminate_value," any_checked = ",any_checked, " all_checked = ",all_checked)
    # make select_all a Global.work_area[Global.Global.current_work_area_name]["select_all"]
    #self.select_all.checked = any_checked
    #self.select_all.indeterminate = not all_checked and any_checked
    ###Global.work_area[Global.current_work_area_name]["self"].select_all.checked = any_checked
    ###Global.work_area[Global.current_work_area_name]["self"].select_all.indeterminate = not all_checked and any_checked
    Global.work_area[Global.current_work_area_name]["menu_select_options"].visible = any_checked
    Global.main_form.select_all.checked = any_checked
    Global.main_form.select_all.indeterminate = not all_checked and any_checked
    #
    pass
    
  
    


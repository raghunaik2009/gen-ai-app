import pandas as pd
from typing import List, Dict, Any
from io import BytesIO
import xlsxwriter
from datetime import datetime
import os
from config.app_config import AppConfig
from config.settings import Settings
from azure.storage.blob import BlobServiceClient, generate_blob_sas, BlobSasPermissions
from datetime import datetime, timedelta
from utils.custom_exceptions import BackendException, NotFoundException
from utils.log_config import logger

class ExcelParser:
    def __init__(self, required_columns: List[str]) -> None:
        self.required_columns = required_columns

    def validate_input_excel(self, file1_content: bytes, file2_content: bytes) -> Dict[str, Any]:
        try:
            df1_cr = pd.read_excel(BytesIO(file1_content))
            df2_cr = pd.read_excel(BytesIO(file2_content))
            missing_columns = [col for col in self.required_columns if col not in df1_cr.columns]
            if missing_columns:
                missing_columns = [col for col in self.required_columns if col not in df2_cr.columns]
                if missing_columns:
                    raise BackendException(f"Error: Missing required columns {", ".join(missing_columns)}")
                else:
                    df_italy = df2_cr
                    df_approval = df1_cr
            else:
                df_italy = df1_cr
                df_approval = df2_cr
            if df1_cr.empty or df2_cr.empty:
                raise BackendException("Excel file is empty")
            df_cr = df_italy.loc[(df_italy.Number.isin(df_approval.Parent)) & (df_italy["Change Management / CAB unit"].notna()) & (df_italy["Change Management / CAB unit"] != "")].reset_index(drop=True)
            if df_cr.empty or df_cr.shape[0]==0:
                raise BackendException("No common CR found between 2 uploaded files")
            #TODO: Need to check whether unique CR values given as count
            return {"valid": True, "df_cr": df_cr, "cr_count":df_cr.shape[0]}
        except Exception as e:
            logger.error(f"{str(e)}")
            raise BackendException(f"Error occured while parsing the excel file: {str(e)}")

class ExceWriter:
    def __init__(self) -> None:
        self.blob_service_client = BlobServiceClient.from_connection_string(Settings.BLOB_STORAGE_CONNECTION_STRING)

    def create_mom_excel_report(self, attendees_app: list, attendees_infra:list, cr_approved_app:list, cr_approved_infra: list, cr_not_approved_app:list, cr_not_approved_infra:list):
        try:
            excel_buffer = BytesIO()
            workbook = xlsxwriter.Workbook(excel_buffer)
            worksheet = workbook.add_worksheet()
            
            # Define formats
            bold_center_top = workbook.add_format({'bold': True, 'align': 'center', 'valign': 'vcenter', "bottom":1, 'top': 5, "left":5, "right":5})
            bold_center_bottom = workbook.add_format({'bold': True, 'align': 'center', 'valign': 'vcenter', "top": 1, 'bottom': 5, "left":5, "right":5})
            medium_grey_bold = workbook.add_format({'bold': True, 'font_color':'white','bg_color': '#A9A9A9', 'border': 5, 'align': 'center'})
            dark_grey_bold = workbook.add_format({'bold': True, 'font_color':'white', 'bg_color': '#696969', 'border': 5, 'align': 'center'})
            light_grey_bold = workbook.add_format({'bold': True, 'bg_color': '#D3D3D3', 'border': 5, 'align': 'center'})

            thick_bottom_right = workbook.add_format({'bottom': 5, 'right': 5, "left":1})
            thick_bottom_left = workbook.add_format({'bottom': 5, 'right': 1, "left":5})
            thick_right = workbook.add_format({'right': 5, "bottom":1, "left":1})
            thick_left = workbook.add_format({'left': 5, "bottom":1, "right":1})
            cancelled_yellow = workbook.add_format({'bold': True, 'bg_color': '#FFEAC1', 'bottom': 5, 'top': 1, 'left': 1, 'right':5, 'align': 'center'})
            blue_thick_bottom_left = workbook.add_format({'bottom': 5, 'bg_color': '#DAEEF3', 'right': 1, "left":5})
            blue_thick_bottom_right = workbook.add_format({'bottom': 5, 'bg_color': '#DAEEF3', 'right': 5, "left":1})
            blue_thick_right = workbook.add_format({'right': 5, 'bg_color': '#DAEEF3', "bottom":1, "left":1})
            blue_thick_left = workbook.add_format({'left': 5, 'bg_color': '#DAEEF3', "bottom":1, "right":1})

            thick_border = workbook.add_format({'border': 5})
            green_bg = workbook.add_format({'bg_color': '#8ec984'})
            lightblue_bg = workbook.add_format({'bg_color': '#DAEEF3'})
            yellow_bg = workbook.add_format({'bg_color': '#FFEAC1'})
            
            # Expand column widths
            for col in range(5):
                worksheet.set_column(col, col, 20)
            
            # Merged title rows
            meeting_text = f"Incontro condivisione change del {datetime.now().date().strftime("%d/%m/%Y")}"
            worksheet.merge_range("A1:E1", meeting_text, bold_center_top)
            worksheet.merge_range("A2:E2", "Società: Allianz, Allianz Bank, Allianz Direct, Allianz Technology, UAA", bold_center_bottom)
            
            # Headers row
            headers = ["Attendees", "Name", "Department", "Name", "Department"]
            for col, header in enumerate(headers):
                worksheet.write(2, col, header, light_grey_bold)
            
            # Sample data
            #first_name_department = [("John", "IT"), ("Doe", "HR"), ("Alice", "Finance"),("Test2","afsh")]
            #second_name_department = [("Bob", "Operations"), ("Eve", "Marketing")]
            
            max_rows = max(len(attendees_app), len(attendees_infra))
            
            # Merge Attendees column
            worksheet.merge_range(3, 0, 2 + max_rows, 0, "", thick_border)
            
            # Add first Name-Department list with light blue background
            for i, (name, dept) in enumerate(attendees_app):
                if i == len(attendees_app)-1:
                    worksheet.write(3 + i, 1, name, blue_thick_bottom_left)
                    worksheet.write(3 + i, 2, dept, blue_thick_bottom_right)
                else:
                    worksheet.write(3 + i, 1, name, blue_thick_left)
                    worksheet.write(3 + i, 2, dept, blue_thick_right)
            
            # Add second Name-Department list without background
            for i, (name, dept) in enumerate(attendees_infra):
                if i == len(attendees_infra)-1:
                    worksheet.write(3 + i, 3, name, thick_bottom_left)
                    worksheet.write(3 + i, 4, dept, thick_bottom_right)
                else:
                    worksheet.write(3 + i, 3, name, thick_left)
                    worksheet.write(3 + i, 4, dept, thick_right)
            
            # Change number and short description data
            #first_change_desc = [("CHG001", "System Update"), ("CHG002", "Security Patch")]
            #second_change_desc = [("CHG003", "Network Upgrade"), ("CHG004", "Data Migration")]
            
            # Approved section headers
            approved_row = 3 + max_rows
            worksheet.write(approved_row, 0, "Approved", medium_grey_bold)
            worksheet.merge_range(approved_row + 1, 0, approved_row + len(cr_approved_app)+len(cr_approved_infra), 0, "", thick_border)
            worksheet.write(approved_row, 1, "Change Number", medium_grey_bold)
            worksheet.merge_range(approved_row, 2, approved_row, 4, "Short Description", medium_grey_bold)

            start_row = approved_row + 1
            
            for i, (chg, desc) in enumerate(cr_approved_app):
                if i == len(cr_approved_app)-1:
                    worksheet.write(start_row + i, 1, chg, blue_thick_bottom_left)
                    worksheet.merge_range(start_row + i, 2, start_row + i, 4, desc, blue_thick_bottom_right)
                else:
                    worksheet.write(start_row + i, 1, chg, blue_thick_left)
                    worksheet.merge_range(start_row + i, 2, start_row + i, 4, desc, blue_thick_right)
            
            start_row += len(cr_approved_app)
            
            for i, (chg, desc) in enumerate(cr_approved_infra):
                worksheet.write(start_row + i, 1, chg, thick_left)
                worksheet.merge_range(start_row + i, 2, start_row + i, 4, desc, thick_right)
            
            # Additional Change number and short description data
            #third_change_desc = [("CHG005", "Database Migration"), ("CHG006", "Firewall Update")]
            #fourth_change_desc = [("CHG007", "Cloud Backup"), ("CHG008", "Server Maintenance")]
            
            # Not Approved section headers
            not_approved_row = start_row + len(cr_approved_infra)
            worksheet.write(not_approved_row, 0, "Not Approved", dark_grey_bold)
            worksheet.merge_range(not_approved_row+1, 0, not_approved_row + len(cr_not_approved_app) + len(cr_not_approved_infra)+1, 0, "", thick_border)
            worksheet.write(not_approved_row, 1, "Change Number", dark_grey_bold)
            worksheet.merge_range(not_approved_row, 2, not_approved_row, 4, "Short Description", dark_grey_bold)

            start_row = not_approved_row + 1
            
            for i, (chg, desc) in enumerate(cr_not_approved_app):
                if i == len(cr_not_approved_app)-1:
                    worksheet.write(start_row + i, 1, chg, blue_thick_bottom_left)
                    worksheet.merge_range(start_row + i, 2, start_row + i, 4, desc, blue_thick_bottom_right)
                else:
                    worksheet.write(start_row + i, 1, chg, blue_thick_left)
                    worksheet.merge_range(start_row + i, 2, start_row + i, 4, desc, blue_thick_right)
            
            start_row += len(cr_not_approved_app)
            
            for i, (chg, desc) in enumerate(cr_not_approved_infra):
                #if i == len(fourth_change_desc)-1:
                #    worksheet.write(start_row + i, 1, chg, thick_bottom_left)
                #    worksheet.merge_range(start_row + i, 2, start_row + i, 4, desc, thick_bottom_right)
                #else:
                worksheet.write(start_row + i, 1, chg, thick_left)
                worksheet.merge_range(start_row + i, 2, start_row + i, 4, desc, thick_right)
            
            # cancelled test adding
            worksheet.write(start_row + len(cr_not_approved_infra), 1, "", thick_bottom_left)
            worksheet.merge_range(start_row + len(cr_not_approved_infra), 2, start_row + len(cr_not_approved_infra), 4, "Cancellata la nostra approvazione", cancelled_yellow)
            # Legend section
            legend_row = start_row + len(cr_not_approved_infra) + 2
            for i in range(legend_row, legend_row+4):
                worksheet.write(i, 0, "Change")

            worksheet.write(legend_row, 1, "Application", lightblue_bg)
            worksheet.write(legend_row+1, 1, "Standard", green_bg)
            worksheet.write(legend_row+2, 1, "Maintenance Window", yellow_bg)
            worksheet.write(legend_row+3, 1, "Infrastructure")

            workbook.close()
            excel_buffer.seek(0)
            current_datetime = datetime.now().strftime("%d-%m-%Y_%H%M%S")
            #download_url = os.path.join('downloads',f"{current_datetime}_cab_mom.xlsx")
            blob_client = self.blob_service_client.get_blob_client(container=Settings.BLOB_CONTAINER_MOM, blob=f"{current_datetime}_cab_mom.xlsx")
            blob_client.upload_blob(excel_buffer, overwrite=True)
            #download_url = blob_client.url
            sas_token = generate_blob_sas(account_name=Settings.BLOB_STORAGE_ACCOUNT,container_name=Settings.BLOB_CONTAINER_MOM,
            blob_name=blob_client.blob_name,account_key=Settings.BLOB_STORAGE_ACCOUNT_KEY, permission=BlobSasPermissions(read=True), expiry=datetime.now() + timedelta(days=365))
            download_url = f"https://{Settings.BLOB_STORAGE_ACCOUNT}.blob.core.windows.net/{Settings.BLOB_CONTAINER_MOM}/{blob_client.blob_name}?{sas_token}"
            #TODO: should enable above code when cloud storage is available
            #with open(download_url, "wb") as f:
                #f.write(excel_buffer.getbuffer())
            return download_url
        except Exception as e:
            logger.error(f"{str(e)}")
            raise BackendException(str(e))

    def cab_report_generator_excel(self, response_list) -> str:
        try:
            excel_buffer = BytesIO()
            workbook = xlsxwriter.Workbook(excel_buffer)
            worksheet = workbook.add_worksheet()
            worksheet.set_column(0, 3, 50)
            
            rest_column_format = workbook.add_format({'bold':True,'bottom':1,'font_size':10})
            first_row_first_column_format = workbook.add_format({'bold': True, 'bg_color': '#DDEBF7','border': 5, 'font_size':10})
            rest_first_row_format = workbook.add_format({'bold': True, 'bg_color': '#DDEBF7','border': 5, 'font_size':10,'align': 'center'})
            rest_values_format = workbook.add_format({'left': 5, 'bottom':1,'font_size':10,'align': 'center'})  
            bottom_row_format = workbook.add_format({'bottom': 5, 'left':5, 'right':5})
            merge_cell_format = workbook.add_format({'right': 5,'left': 5, 'bottom':5,'font_size':10,'align': 'center'}) 
            rest_column_red_format = workbook.add_format({'bold':True,'bottom':1,'font_size':10, 'font_color':'#FF0000'})
            date_format_values = workbook.add_format({'num_format':'dd/mm/yyyy hh:mm:ss','left': 5, 'bottom':1,'font_size':10,'align': 'center'})
            
            # Initialize row and col variables for writing to Excel
            row = 0
            col = 0
            for response_pydantic in response_list:
                # Add light blue background color and make it bold for the start row
                
                response_dict = response_pydantic.model_dump()
                rest_response_items = iter(response_dict.items())        
                first_item = next(rest_response_items)
                worksheet.write(row, col, "Change #", first_row_first_column_format) #bold_light_blue_bg
                worksheet.write(row, col + 1, first_item[1], rest_first_row_format) #bold_light_blue_bg
                # Add "Note" and "Action" columns with merging cells and bold formatting
                for i, column_name in enumerate(["note", "action"], start=2):
                    # Write column name in bold
                    worksheet.write(row, col + i, column_name, rest_first_row_format)

                    # Merge cells under the "Note" and "Action" columns
                    start_merge_row = row + 1
                    end_merge_row = start_merge_row + len(response_dict) - 2
                    worksheet.merge_range(start_merge_row, col + i, end_merge_row, col + i, "", merge_cell_format)

                for column_name, column_value in rest_response_items:
                    row += 1
                    if column_name in ["start_date", "end_date"]:
                        worksheet.write(row, col, AppConfig.excel_output_map.get(column_name),rest_column_format)
                        worksheet.write(row, col + 1, column_value, date_format_values)
                    elif column_name in ["probability_of_error","application_impact_eval","change_mandatory_eval"]:
                        worksheet.write(row, col, AppConfig.excel_output_map.get(column_name), rest_column_red_format)
                        worksheet.write(row, col + 1, column_value, rest_values_format)
                    else:
                        worksheet.write(row, col, AppConfig.excel_output_map.get(column_name),rest_column_format)
                        worksheet.write(row, col + 1, column_value, rest_values_format)
                worksheet.conditional_format(row, col, row, col + 1,{'type': 'no_errors', 'format': bottom_row_format})
                # Add two empty rows after each row of data
                row += 3
            # Close the workbook
            workbook.close()
            excel_buffer.seek(0)
            current_datetime = datetime.now().strftime("%d-%m-%Y_%H%M%S")
            download_url = os.path.join('downloads',f"{current_datetime}_cab_report.xlsx")
            #blob_client = self.blob_service_client.get_blob_client(container=Settings.BLOB_CONTAINER_NAME, blob=f"{file_id}_cab_report.xlsx")
            #blob_client.upload_blob(excel_buffer, overwrite=True)
            #download_url = blob_client.url
            blob_client = self.blob_service_client.get_blob_client(container=Settings.BLOB_CONTAINER_CAB, blob=f"{current_datetime}_cab_report.xlsx")
            blob_client.upload_blob(excel_buffer, overwrite=True)
            sas_token = generate_blob_sas(account_name=Settings.BLOB_STORAGE_ACCOUNT,container_name=Settings.BLOB_CONTAINER_CAB,
            blob_name=blob_client.blob_name,account_key=Settings.BLOB_STORAGE_ACCOUNT_KEY, permission=BlobSasPermissions(read=True), expiry=datetime.now() + timedelta(days=365))
            download_url = f"https://{Settings.BLOB_STORAGE_ACCOUNT}.blob.core.windows.net/{Settings.BLOB_CONTAINER_CAB}/{blob_client.blob_name}?{sas_token}"

            #TODO: should enable above code when cloud storage is available
            #with open(download_url, "wb") as f:
            #    f.write(excel_buffer.getbuffer())
            return download_url
        except Exception as e:
            logger.error(f"{str(e)}")
            raise BackendException(str(e))

    def future_cab_report_generator(self, cr_records):
        try:
            cr_records_list = [cr_record.model_dump() for cr_record in cr_records]
            df = pd.DataFrame(cr_records_list)
            excel_buffer = BytesIO()
            with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:
                df.to_excel(writer, index=False)
            excel_buffer.seek(0)
            #file_name = f"future_cab_report.xlsx"
            #blob_client = self.blob_service_client.get_blob_client(container=Settings.BLOB_CONTAINER_NAME, blob=file_name)
            #blob_client.upload_blob(excel_buffer, overwrite=True)
            #download_url = blob_client.url
            #current_datetime = datetime.now()
            #download_url = os.path.join('downloads',file_name)
            current_datetime = datetime.now().strftime("%d-%m-%Y_%H%M%S")
            blob_client = self.blob_service_client.get_blob_client(container=Settings.BLOB_CONTAINER_FURURE_CAB, blob=f"{current_datetime}_future_cab.xlsx")
            blob_client.upload_blob(excel_buffer, overwrite=True)
            sas_token = generate_blob_sas(account_name=Settings.BLOB_STORAGE_ACCOUNT,container_name=Settings.BLOB_CONTAINER_FURURE_CAB,
            blob_name=blob_client.blob_name,account_key=Settings.BLOB_STORAGE_ACCOUNT_KEY, permission=BlobSasPermissions(read=True), expiry=datetime.now() + timedelta(days=365))
            download_url = f"https://{Settings.BLOB_STORAGE_ACCOUNT}.blob.core.windows.net/{Settings.BLOB_CONTAINER_FURURE_CAB}/{blob_client.blob_name}?{sas_token}"

            #with open(download_url, "wb") as f:
                #f.write(excel_buffer.getbuffer())
            #TODO: should enable above code when cloud storage is available
            #df.to_excel(download_url, index=False)
            return download_url
        except Exception as e:
            raise BackendException(str(e))
    
    def download_sample_excel_file(self):
        try:
            #sas_token = generate_blob_sas(account_name="account_name",
            #                              container_name=Settings.BLOB_CONTAINER_NAME,
            #                              blob_name="sample_input.xlsx",
            #                             account_key="account_key",
            #                              permission=datetime.utcnow() + timedelta(minutes=5))
            sas_token = generate_blob_sas(account_name=Settings.BLOB_STORAGE_ACCOUNT,container_name=Settings.BLOB_CONTAINER_SAMPLE_INPUT,
            blob_name=Settings.SAMPLE_INPUT_BLOB,account_key=Settings.BLOB_STORAGE_ACCOUNT_KEY, permission=BlobSasPermissions(read=True), expiry=datetime.now() + timedelta(minutes=5))            
            download_url = f"https://{Settings.BLOB_STORAGE_ACCOUNT}.blob.core.windows.net/{Settings.BLOB_CONTAINER_SAMPLE_INPUT}/{Settings.SAMPLE_INPUT_BLOB}?{sas_token}"
            #blob_url = "downloads/sample_query_snow.xlsx"
            return download_url
        except Exception as e:
            logger.error(f"{str(e)}")
            raise BackendException(str(e))
    
if __name__=="__main__":
    attendees_app = [("Alberto Acerbi","AZT"),("Andrea Liberati", "AZT"),("Carlo Carbonara", "AZT"),("Carmine Di Biase", "AZT"),("Claudio Novacco", "ABk")]
    attendees_infra = [("Angela Localzo","AZT"),("Luca Ghezzo", "AZBk"),("Maria Giovanna De Vecchi", "AZ"),("Carmine", "AZT")]
    cr_approved_app = [("CHG0539309","Vidaut - Attivazione Assegni - UserStory: 1117513 - Vidaut - attivazione assegni"),("CHG0523309","Rollout Profilazione Agenzie Services to Cloud Fase Finale"),("CHG0539323","QUAD - Errore su Estratto conto fonti acquisitive")]
    cr_approved_infra = [("CHG0442274","[Config] [Netscaler] Upgrade Certificate for https://extsvc.unicreditallianzassicurazioni.it (Quotatore"),("CHG0442223","[Patching] Oracle 19c RUOct2024 client patching"),("CHG0442274","[Cloudification] SicurBank"),("CHG1442234","[Cloudification] Pentaho Dama")]
    cr_not_approved_app = [("CHG0540310","{Modification}SSL Cipher update and backend port update"),("CHG0540310", "Cipher update and backend port update")]
    cr_not_approved_infra = [("CHG0640610","Update and backend port update")] 
    excel_writer = ExceWriter()
    excel_writer.create_mom_excel_report(attendees_app, attendees_infra, cr_approved_app, cr_approved_infra, cr_not_approved_app, cr_not_approved_infra)
import wx
from openpyxl import Workbook
from openpyxl.styles import PatternFill, Side, Border, Alignment, Font
from openpyxl.utils import get_column_letter


class Writer:
    def __init__(self, app):
        self.app = app


    def write_monthly_performance_report(self, path: str):
        self.app.ui.main_window.set_values(action='Writing in file...')
        self.app.ui.main_window.set_values(progress=0)
        self.app.ui.main_window.set_cursor(cursor='busy')

        wb = Workbook()
        # delete the default created sheet
        del wb['Sheet']
        unit_progress_increment = 100 // len(self.app.core.analyzer.generated_data)

        for progress_mul, (city, city_data) in enumerate(self.app.core.analyzer.generated_data.items(), start=1):
            self.app.ui.main_window.set_values(action=f'Writing data for {city}...')
            wx.MilliSleep(100)
            # Create a new worksheet with the title of city name
            wb.create_sheet(city)
            ws = wb[city]

            # Calculate the maximum columns, which will be used (agent_data columns + 1 col for city name)
            agent_data_cols = len(city_data['agents_data'][0])
            max_cols = agent_data_cols + 1
            min_cols = 7
            max_cols = max(max_cols, min_cols)
            max_col_letter = get_column_letter(max_cols)

            # some useful variables
            h_center_align = Alignment(horizontal='center')
            bold_font = Font(bold=True)
            purple_fill = PatternFill(fill_type='solid', start_color='cc99ff', end_color='cc99ff')
            white_fill = PatternFill(fill_type='solid', start_color='ffffff', end_color='ffffff')
            thin_border_style = Side(border_style='thin', color='000000')
            medium_border_style = Side(border_style='medium', color='000000')
            thin_border = Border(
                left=thin_border_style,
                right=thin_border_style,
                top=thin_border_style,
                bottom=thin_border_style
            )
            medium_border = {
                'left': Border(left=medium_border_style),
                'right': Border(right=medium_border_style),
                'top': Border(top=medium_border_style),
                'bottom': Border(bottom=medium_border_style),
            }

            # Calculate the maximum rows, which will be used (no of agents + 18 for other data)
            no_of_agents = len(city_data['agents_data'])
            max_rows = no_of_agents + 18

            # fill the background of all required cells and place the borders at the end
            bg_color = PatternFill(fill_type='solid', start_color='ccccff', end_color='ccccff')
            for row in range(1, max_rows + 1):
                for col in range(1, max_cols + 1):
                    cell = ws.cell(row=row, column=col)
                    cell.fill = bg_color

                    # border placement
                    if col == max_cols:
                        if row == max_rows:
                            cell.border = Border(right=medium_border_style, bottom=medium_border_style)

                        else:
                            cell.border = medium_border['right']

                        continue

                    if row == max_rows:
                        cell.border = medium_border['bottom']

            # Write the name of the city
            ws['A1'] = city
            ws['A1'].font = Font('Times New Roman', 20, bold=True, underline='single')
            ws['A1'].fill = purple_fill
            ws['A1'].alignment = Alignment(horizontal='center', vertical='center')
            ws['A1'].border = Border(
                left=medium_border_style,
                right=medium_border_style,
                top=medium_border_style,
                bottom=medium_border_style
            )
            ws.merge_cells(f'A1:A{max_rows}')

            # Write the text: Helpdesk Closed Tickets Report of (September 2025) for testing
            ws['B1'] = (f'Helpdesk Closed Tickets Report of {city_data['time_data']['date_data']['month']} '
                        f'{city_data['time_data']['date_data']['year']}')
            ws['B1'].alignment = h_center_align
            ws['B1'].font = bold_font
            ws['B1'].fill = purple_fill
            ws['B1'].border = Border(
                left=medium_border_style,
                right=medium_border_style,
                top=medium_border_style,
                bottom=medium_border_style
            )
            ws.merge_cells(f'B1:{max_col_letter}1')

            # Write titles data
            titles_data = city_data['titles_data']
            for i, title_data in enumerate(titles_data.items(), 2):
                col_letter = get_column_letter(i)
                ws[f'{col_letter}3'] = title_data[0]
                ws[f'{col_letter}3'].font = bold_font
                ws[f'{col_letter}3'].fill = white_fill
                ws[f'{col_letter}3'].alignment = h_center_align
                ws[f'{col_letter}3'].border = Border(
                    left=Side('thin'), bottom=Side('thin'), top=medium_border_style
                )

                ws[f'{col_letter}4'] = title_data[1]
                ws[f'{col_letter}4'].fill = white_fill
                ws[f'{col_letter}4'].alignment = h_center_align
                ws[f'{col_letter}4'].border = Border(Side('thin'), bottom=medium_border_style)

                # check if it is the last iteration, then gave the border also on the right side
                temp = list(titles_data.items())[-1][0]
                if temp == title_data[0]:
                    # it means that this is the last iteration, update the borders
                    ws[f'{col_letter}3'].border = Border(
                        left=Side('thin'), bottom=Side('thin'), top=medium_border_style, right=medium_border_style
                    )
                    ws[f'{col_letter}4'].border = Border(
                        left=Side('thin'), bottom=medium_border_style, right=medium_border_style
                    )

            # Write the data about resolution time
            resolution_time_data = city_data['time_data']['time_data']

            # First write the title for this section: "Resolution Time"
            ws['B6'] = 'Resolution Time'
            ws['B6'].font = bold_font
            ws['B6'].fill = purple_fill
            ws['B6'].alignment = h_center_align
            ws['B6'].border = Border(top=medium_border_style, right=medium_border_style)
            ws.merge_cells('B6:F6')
            # Now write the actual data
            for i, time_data in enumerate(resolution_time_data.items(), start=2):
                col_letter = get_column_letter(i)

                ws[f'{col_letter}7'] = time_data[0]
                ws[f'{col_letter}7'].font = bold_font  # bold this cell, because it contains the title
                ws[f'{col_letter}7'].fill = white_fill
                ws[f'{col_letter}7'].alignment = h_center_align
                ws[f'{col_letter}7'].border = Border(
                    left=Side('thin'), right=Side('thin'), top=Side('thin'), bottom=Side('thin')
                )

                ws[f'{col_letter}8'] = time_data[1]
                ws[f'{col_letter}8'].fill = white_fill
                ws[f'{col_letter}8'].alignment = h_center_align
                ws[f'{col_letter}8'].border = Border(left=Side('thin'))

                # check for last iteration
                if time_data[0] == 'Average time':
                    ws[f'{col_letter}7'].border = Border(
                        left=Side('thin'), right=medium_border_style, top=Side('thin'), bottom=Side('thin')
                    )
                    ws[f'{col_letter}8'].border = Border(
                        left=Side('thin'), right=medium_border_style
                    )

            # Now write a constant text
            ws['B9'] = (
                '''Sir - Please be noted that the above TAT Matrix includes Open till Closed Time. So far, we''' 
                ''' don't have '''
                '''moved time fetching facility in CMS that can reflect actual ticket handling time of an agent''' 
                ''' or Dept.'''
            )
            ws['B9'].font = bold_font
            ws['B9'].border = medium_border['top']

            ws['B10'] = 'Hopefully done in future CMS reporting.'
            ws['B10'].font = bold_font
            ws['B10'].border = Border(bottom=medium_border_style)
            ws.merge_cells(f'B9:{max_col_letter}9')
            ws.merge_cells(f'B10:{max_col_letter}10')

            # Now write the data about agents
            agents_data = city_data['agents_data']
            # First write the title
            ws['B11'] = 'Tickets per agent'
            ws['B11'].font = bold_font
            ws['B11'].fill = purple_fill
            ws['B11'].alignment = h_center_align
            ws['B11'].border = Border(
                top=medium_border_style, right=medium_border_style
            )
            ws.merge_cells(f'B11:{get_column_letter(1 + len(agents_data[0]))}11')

            # Write the titles
            for i, key in enumerate(agents_data[0], start=2):
                col_letter = get_column_letter(i)
                ws[f'{col_letter}12'] = key
                ws[f'{col_letter}12'].font = bold_font
                ws[f'{col_letter}12'].fill = white_fill
                ws[f'{col_letter}12'].alignment = h_center_align
                ws[f'{col_letter}12'].border = Border(left=Side('thin'), top=Side('thin'))

                # check for last iteration
                if key == 'Grand Total':
                    ws[f'{col_letter}12'].border = Border(
                        left=Side('thin'), top=Side('thin'), right=medium_border_style
                    )

            # Now write the actual agents data
            for row, agent_data in enumerate(agents_data, start=13):
                for col, key in enumerate(agent_data, start=2):
                    col_letter = get_column_letter(col)

                    # Write the corresponding data
                    ws[f'{col_letter}{row}'] = agent_data[key]
                    ws[f'{col_letter}{row}'].fill = white_fill
                    ws[f'{col_letter}{row}'].alignment = h_center_align
                    ws[f'{col_letter}{row}'].border = Border(left=Side('thin'), top=Side('thin'))

                    # check for last row iteration
                    right = False
                    bottom = False
                    if key == 'Grand Total':
                        right = True
                        ws[f'{col_letter}{row}'].border = Border(
                            left=Side('thin'), top=Side('thin'), right=medium_border_style
                        )

                    if row == len(agents_data) - 1 + 13:
                        bottom = True
                        ws[f'{col_letter}{row}'].border = Border(
                            left=Side('thin'), top=Side('thin'), bottom=medium_border_style
                        )

                    if right and bottom:
                        ws[f'{col_letter}{row}'].border = Border(
                            left=Side('thin'), top=Side('thin'),
                            right=medium_border_style, bottom=medium_border_style
                        )

            next_row = row + 1
            # Now write the data about repeated tickets count
            # Write the mean section heading
            ws[f'B{next_row + 1}'] = 'Repeated tickets count'
            ws[f'B{next_row + 1}'].font = bold_font
            ws[f'B{next_row + 1}'].fill = purple_fill
            ws[f'B{next_row + 1}'].alignment = h_center_align
            ws[f'B{next_row + 1}'].border = Border(top=medium_border_style, right=medium_border_style)
            ws.merge_cells(f'B{next_row + 1}:C{next_row + 1}')

            # Write the column titles
            ws[f'B{next_row + 2}'] = 'Repetition'
            ws[f'B{next_row + 2}'].font = bold_font
            ws[f'B{next_row + 2}'].fill = white_fill
            ws[f'B{next_row + 2}'].alignment = h_center_align
            ws[f'B{next_row + 2}'].border = Border(
                left=Side('thin'),
                right=Side('thin'),
                top=Side('thin'),
                bottom=Side('thin')
            )

            ws[f'C{next_row + 2}'] = 'Count'
            ws[f'C{next_row + 2}'].font = bold_font
            ws[f'C{next_row + 2}'].fill = white_fill
            ws[f'C{next_row + 2}'].alignment = h_center_align
            ws[f'C{next_row + 2}'].border = Border(
                left=Side('thin'),
                right=medium_border_style,
                top=Side('thin'),
                bottom=Side('thin')
            )

            # Write the actual data
            tickets_count_data = city_data['tickets_count_data']['tickets_count_numbers']
            for row, ticket_data in enumerate(tickets_count_data.items(), start=next_row + 3):
                ws[f'B{row}'] = ticket_data[0]
                ws[f'B{row}'].font = bold_font
                ws[f'B{row}'].fill = white_fill
                ws[f'B{row}'].alignment = h_center_align
                ws[f'B{row}'].border = Border(
                    top=Side('thin'), right=Side('thin')
                )

                ws[f'C{row}'] = ticket_data[1]
                ws[f'C{row}'].font = bold_font
                ws[f'C{row}'].fill = white_fill
                ws[f'C{row}'].alignment = h_center_align
                ws[f'C{row}'].border = Border(
                    top=Side('thin'), right=medium_border_style
                )

                if row == max_rows:
                    ws[f'B{row}'].border = Border(
                        top=Side('thin'), right=Side('thin'), bottom=medium_border_style
                    )
                    ws[f'C{row}'].border = Border(
                        top=Side('thin'), right=medium_border_style, bottom=medium_border_style
                    )

            # Finally write the total tickets
            total_tickets = city_data['total_tickets']
            ws[f'{get_column_letter(max_cols - 2)}{next_row + 3}'] = f'Total Tickets: {total_tickets}'
            ws[f'{get_column_letter(max_cols - 2)}{next_row + 3}'].font = Font(size=18, bold=True)
            ws[f'{get_column_letter(max_cols - 2)}{next_row + 3}'].fill = purple_fill
            ws[f'{get_column_letter(max_cols - 2)}{next_row + 3}'].alignment = h_center_align
            ws[f'{get_column_letter(max_cols - 2)}{next_row + 3}'].border = Border(
                left=medium_border_style,
                right=medium_border_style,
                top=medium_border_style,
                bottom=medium_border_style,
            )
            ws.merge_cells(
                f'{get_column_letter(max_cols - 2)}{next_row + 3}:{get_column_letter(max_cols - 1)}{next_row + 3}')

            # update the progress
            self.app.ui.main_window.set_values(progress=unit_progress_increment * progress_mul)


        wb.save(path)


    def write_repeated_tickets_report(self, path: str):
        # current block
        workbook = Workbook()

        # delete the default sheet
        del workbook['Sheet']
        unit_progress_increment = 100 // len(self.app.core.analyzer.generated_data)
        self.app.ui.main_window.set_values(progress=0)
        self.app.ui.main_window.set_cursor('busy')

        for progress_mul, (city, city_data) in enumerate(self.app.core.analyzer.generated_data.items(), start=1):
            self.app.ui.main_window.set_values(action=f'Writing data for {city}')
            wx.MilliSleep(100)
            # create a new sheet with the city name
            workbook.create_sheet(city)
            ws = workbook[city]
            # increase the sheet zoom level
            ws.sheet_view.zoomScale = 130
            # increase the height of first row
            ws.row_dimensions[1].height = 33

            for col, (count_text, emails_list) in enumerate(
                    city_data['tickets_count_data']['tickets_count_names'].items(), start=1
            ):
                col_letter = get_column_letter(col)
                ws[f'{col_letter}1'] = count_text
                ws[f'{col_letter}1'].font = Font('Cambria', 16)
                ws[f'{col_letter}1'].alignment = Alignment(horizontal='center', vertical='center')
                ws[f'{col_letter}1'].fill = PatternFill('solid', 'd4ff4b', 'd4ff4b')
                ws[f'{col_letter}1'].border = Border(
                    left=Side('medium'),
                    right=Side('medium'),
                    top=Side('medium'),
                    bottom=Side('medium'),
                )
                ws.column_dimensions[col_letter].width = 45

                # write all the emails
                for row, email in enumerate(emails_list, start=2):
                    ws[f'{col_letter}{row}'] = email
                    ws[f'{col_letter}{row}'].font = Font('Segoe UI', 11)
                    ws[f'{col_letter}{row}'].alignment = Alignment(vertical='center', indent=3)
                    ws[f'{col_letter}{row}'].border = Border(
                        left=Side('thin'),
                        right=Side('thin'),
                        top=Side('thin'),
                        bottom=Side('thin'),
                    )

                    # find the fill color
                    if col_letter == 'B':
                        if row % 2 == 0:
                            fill_color = 'e7ffbd'

                        else:
                            fill_color = 'cdff70'

                    else:
                        if row % 2 == 0:
                            fill_color = 'cdff70'

                        else:
                            fill_color = 'e7ffbd'


                    ws[f'{col_letter}{row}'].fill = PatternFill('solid', fill_color, fill_color)
                    # increase the row height
                    ws.row_dimensions[row].height = 26

                    self.app.ui.main_window.set_values(progress=unit_progress_increment * progress_mul)

        workbook.save(path)


    def write_file(self, path: str, is_repeated_tickets: int):
        try:
            if is_repeated_tickets:
                self.write_repeated_tickets_report(path=path)

            else:
                self.write_monthly_performance_report(path=path)

            self.app.ui.main_window.set_values(action='File written successfully')
            self.app.ui.main_window.set_values(progress=100)
            self.app.ui.main_window.set_cursor('default')

            self.app.ui.main_window.ask_file_open(path=path)

            return {'success': True}

        except Exception as e:
            self.app.ui.main_window.set_values(action='Failed to write the file')
            self.app.ui.main_window.set_values(progress=0)
            self.app.ui.main_window.set_cursor('default')

            if isinstance(e, PermissionError):
                return {
                    'success': False,
                    'msg_info': {
                        'title': 'File permission error',
                        'message': 'The file you selected in save as dialog, is most \n'
                                   'probably opened in another program. Please close \n'
                                   'this file in all apps, and then try to save it again.'
                    }
                }

            return {
                'success': False,
                'msg_info': {
                    'title': 'Unexpected error',
                    'message': f'Following error occurred while writing the file: \n{str(e)}'
                }
            }



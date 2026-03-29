import calendar

import pandas as pd
import datetime
import os

import wx


class Analyzer:
    def __init__(self, app):
        self.app = app
        self.generated_data = None
        self.df = None


    def generate_data(self):
        self.app.ui.main_window.set_values(progress=0)
        self.app.ui.main_window.set_cursor(cursor='busy')

        data = {}
        cities = self.df['City'].unique().tolist()
        unit_progress_increment = 100 // len(cities)

        for i, city in enumerate(cities, start=1):
            self.app.ui.main_window.set_values(action=f'Generating data for {city}...')
            # Sleep for 100ms to make the process slower, for better ui experience
            wx.MilliSleep(100)

            df = self.df[self.df['City'] == city]

            # Calculate the total tickets
            total_tickets = df['Status By'].count()

            # Calculate the titles data
            titles_data = self.calculate_titles_data(df)

            # Calculate the time data
            datetime_data = self.calculate_datetime_data(df)

            # Calculate the agents related data
            agents_data = self.calculate_agent_data(df)

            # Calculate the tickets count data
            tickets_count_data = self.calculate_tickets_count_data(df)

            data[city] = {
                'total_tickets': total_tickets,
                'titles_data': titles_data,
                'time_data': datetime_data,
                'agents_data': agents_data,
                'tickets_count_data': tickets_count_data
            }

            self.app.ui.main_window.set_values(progress=unit_progress_increment * i)

        self.generated_data = data
        self.app.ui.main_window.set_cursor('default')
        self.app.ui.main_window.set_values(action='Data generated successfully')
        # Make the visualize and save buttons Enabled
        self.app.ui.main_window.set_buttons_states(visualize=True, save=True)


    def calculate_tickets_count_data(self, df: pd.DataFrame):
        tickets_count = df['Customer Email'].value_counts()

        tickets_no_count = tickets_count.value_counts().to_dict()
        del tickets_no_count[1]

        # calculate the count values which are greater than 3
        count_gt_3 = 0
        for count in tickets_no_count.items():
            if count[0] > 3:
                count_gt_3 += count[1]


        count_dict = {
            'Tickets repeated (count = 2)': tickets_no_count.get(2, 0),
            'Tickets repeated (count = 3)': tickets_no_count.get(3, 0),
            'Tickets repeated (count > 3)': count_gt_3
        }

        tickets_count_dict = {}

        for i in tickets_count.items():
            if i[1] > 3:
                if tickets_count_dict.get('Tickets repeated (count > 3)'):
                    tickets_count_dict['Tickets repeated (count > 3)'].append(i[0])

                else:
                    tickets_count_dict['Tickets repeated (count > 3)'] = [i[0]]

            elif i[1] in (2, 3):
                if tickets_count_dict.get(f'Tickets repeated (count = {i[1]})'):
                    tickets_count_dict[f'Tickets repeated (count = {i[1]})'].append(i[0])

                else:
                    tickets_count_dict[f'Tickets repeated (count = {i[1]})'] = [i[0]]

        # reverse the dictionary
        tickets_count_dict = dict(reversed(tickets_count_dict.items()))


        return {
            'tickets_count_numbers': count_dict,
            'tickets_count_names': tickets_count_dict
        }


    def calculate_agent_data(self, df: pd.DataFrame):
        agents_data = []

        # Get all the unique agent names
        agent_names = df['Status By'].unique().tolist()

        # Get all unique titles
        titles = df['Title'].unique().tolist()

        # Select the agent related data from the whole data, and then count the desired title names
        for agent_name in agent_names:
            agent_specific_data = df[df['Status By'] == agent_name]

            agent_data = {'Agent name': agent_name[: -15].replace('.', ' ').title()}
            titles_dict = agent_specific_data['Title'].value_counts().reindex(titles, fill_value='-').to_dict()
            agent_data.update(titles_dict)
            grand_total = 0

            # Now calculate the grand total
            for title_count in titles_dict.values():
                grand_total += title_count if title_count != '-' else 0

            agent_data['Grand Total'] = grand_total

            agents_data.append(agent_data)


        return agents_data


    @staticmethod
    def get_str_time(input_data) -> str:
        if input_data.days != 0:
            output_string = f'{input_data.days}d, {input_data.hours}h, {input_data.minutes}m'

        else:
            if input_data.hours != 0:
                output_string = f'{input_data.hours}h, {input_data.minutes}m'

            else:
                if input_data.minutes != 0:
                    output_string = f'{input_data.minutes}m, {input_data.seconds}s'

                else:
                    output_string = f'{input_data.seconds}s'

        return output_string


    def calculate_datetime_data(self, df: pd.DataFrame):
        # Calculate the month and year
        mean_date = df['Creation Date'].mean()
        month = calendar.month_name[mean_date.month]
        year = mean_date.year

        # Calculate the age
        age_time = df['Status Date'] - df['Creation Date']

        # Calculate the time for (within 12hours), (within 24hours) ...

        mask1 = age_time <= datetime.timedelta(hours=12)
        mask2 = (age_time > datetime.timedelta(hours=12)) & (age_time <= datetime.timedelta(hours=24))
        mask3 = (age_time > datetime.timedelta(hours=24)) & (age_time <= datetime.timedelta(hours=48))
        mask4 = age_time > datetime.timedelta(hours=48)
        avg_time = age_time.mean()

        return {
            'date_data': {
                'month': month,
                'year': year
            },
            'time_data': {
                'Within 12 Hrs': age_time[mask1].count(),
                'Within 24 Hrs': age_time[mask2].count(),
                'Within 48 Hrs': age_time[mask3].count(),
                'Above 48 Hrs': age_time[mask4].count(),
                'Average time': self.get_str_time(avg_time.components)
            }
        }


    def calculate_titles_data(self, df: pd.DataFrame):
        # Get all titles
        titles = df['Title'].unique().tolist()

        # Get the repetition for of all titles
        titles_data = {}

        for title in titles:
            title_count = df[df['Title'] == title]['Title'].count()
            titles_data[title] = title_count

        return titles_data


    def open_file(self, path: str):
        # ham file ki opening per kuch cheezain ensure karain gay:
        # kya is file may wo saray columns mojood to hain na, jo kay chahiyay hain, for data analysis.
        # kya is file may jo creation and status dates walay column diyay gayay hain, wo pd.to_datetime say
        #  datetime may convert to ho rahay hain na.

        # First of all, open the file and create dataframe of it
        _, ext = os.path.splitext(path)
        self.app.ui.main_window.set_values(action='Opening the file...')
        try:
            if ext == '.csv':
                self.df = pd.read_csv(path)
                self.app.ui.main_window.set_values(action='File read successfully')
                self.app.ui.main_window.set_values(progress=50)

            elif ext == '.xlsx':
                self.df = pd.read_excel(path)
                self.app.ui.main_window.set_values(action='File read successfully')
                self.app.ui.main_window.set_values(progress=50)

            else:
                self.app.ui.main_window.set_values(action='Cannot open the file')
                self.app.ui.main_window.set_values(progress=0)
                return {
                    'success': False,
                    'msg_info': {
                        'title': 'Invalid file',
                        'message': 'Your selected file is not supported. File extension should be csv or xlsx.'
                    }
                }

        except Exception as e:
            self.app.ui.main_window.set_values(action='Cannot open the file')
            self.app.ui.main_window.set_values(progress=0)
            return {
                'success': False,
                'msg_info': {
                    'title': 'Unexpected error',
                    'message': f'Error occurred:\n{str(e)}'
                }
            }

        # Remove the spaces around column labels
        self.df.columns = self.df.columns.str.strip()

        # Columns we need:
        needed_columns = ['City', 'Creation Date', 'Status Date', 'Status By', 'Customer Email', 'Title']
        self.app.ui.main_window.set_values(action='Checking the columns...')
        for column in needed_columns:
            if column not in self.df.columns:
                self.app.ui.main_window.set_values(action='Cannot open the file')
                self.app.ui.main_window.set_values(progress=0)
                return {
                    'success': False,
                    'msg_info': {
                        'title': 'Column not found',
                        'message': f'The column "{column}" not found in your data file. This column is required!'
                    }
                }

        # Now check for the datetime related columns, that they should be convertable by pd.to_datetime
        self.app.ui.main_window.set_values(action='Checking for date time related columns...')
        self.app.ui.main_window.set_values(progress=80)
        try:
            self.df['Status Date'] = pd.to_datetime(self.df['Status Date'])
            self.df['Creation Date'] = pd.to_datetime(self.df['Creation Date'])

        except Exception as e:
            self.app.ui.main_window.set_values(action='Cannot open the file')
            self.app.ui.main_window.set_values(progress=0)
            return {
                'success': False,
                'msg_info': {
                    'title': 'Date time convertion error',
                    'message': f'Error occurred:\n{str(e)}'
                }
            }

        # Now show the quick stats
        quick_stats = self.generate_quick_stats()
        self.app.ui.main_window.set_values(quick_stats=quick_stats)

        self.app.ui.main_window.set_values(action='File opened successfully')
        self.app.ui.main_window.set_values(progress=100)

        self.app.ui.main_window.set_buttons_states(generate=True, visualize=False, save=False)
        return {'success': True}


    def generate_quick_stats(self):
        overall_tickets = self.df['Status By'].count()
        cities = self.df['City'].unique().tolist()

        quick_stats = f'Overall Tickets: {overall_tickets}\nTotal Cities: {len(cities)}\n'

        # Add the names of cities
        for city in cities:
            quick_stats += f'\t⦿ {city}\n'

        quick_stats += '\n\n'

        # Add city wise data
        quick_stats += 'City wise data\n'
        for no, city in enumerate(cities, start=1):
            quick_stats += f'{no}. {city}\n'

            # Now add the related city data
            df = self.df[self.df['City'] == city]

            total_tickets = df['Status By'].count()
            agents: list[str] = df['Status By'].unique().tolist()

            quick_stats += f'\t● Total tickets: {total_tickets}\n'
            quick_stats += f'\t● Agents:\n'

            for agent in agents:
                quick_stats += f'\t\t• {agent[: -15].replace('.', ' ').title()}\n'

            quick_stats += '\n'


        return quick_stats

from os import startfile


class Misc:
    def __init__(self, app):
        self.app = app


    def get_visualization_data(self) -> dict:
        data = {}
        temp = {}

        for city, city_data in self.app.core.analyzer.generated_data.items():
            temp[city] = city_data['time_data']['time_data']

        keys = [
            'Within 12 Hrs',
            'Within 24 Hrs',
            'Within 48 Hrs',
            'Above 48 Hrs'
        ]

        for city, time_data in temp.items():
            for key in keys:
                value = time_data[key]

                if data.get(key) is None:
                    data[key] = [
                        [city],
                        [value]
                    ]


                else:
                    data[key][0].append(city)
                    data[key][1].append(value)


        return data


    def open_file(self, path):
        startfile(path)

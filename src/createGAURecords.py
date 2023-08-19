import pandas as pd

class DataProcessor:
    def __init__(self, excel_path, csv_path):
        self.excel_path = excel_path
        self.csv_path = csv_path
        self.data = None
        self.csv_data = None
        self.merged_data = None

    def load_excel(self):
        self.data = pd.read_excel(self.excel_path)
        self.data['NEW_CURRENT_NAME'] = self.data['CURRENT NAME'].apply(
            lambda x: x.rsplit(':', 1)[-1] if ':' in x else x
        )

    def load_csv(self):
        self.csv_data = pd.read_csv(self.csv_path)

    def merge_and_extract(self):
        self.merged_data = pd.merge(
            self.data,
            self.csv_data,
            left_on='NEW_CURRENT_NAME',
            right_on='General Accounting Unit Name',
            how='left'
        )

        # drop trash columns
        self.merged_data.drop(
            columns=[
                "CURRENT NAME",
                "QuickBooks Id",
                "General Accounting Unit Name"
            ],
            inplace=True,
        )
        record_ids = self.merged_data['Record ID']
        return record_ids

   

    def export_clasess_csv(self):
        
        #Delete Action
        self.merged_data['Active'] = self.data['ACTION'].apply(lambda x: 1 if x == 'CHANGE' else '')
        self.merged_data['General Accounting Unit Name'] = self.data.apply(
            lambda row: row['NEW NAME'] if row['ACTION'] in ['CHANGE'] else row['NEW_CURRENT_NAME'],
            axis=1
        )

        self.merged_data.drop(
            columns=[
                "ACTION",
                "NEW_CURRENT_NAME",
                "NEW NAME"
            ],
            inplace=True,
        )

        column_order = ['Record ID', 'General Accounting Unit Name', 'Active'] 
        self.merged_data= self.merged_data[column_order]

if __name__ == "__main__":
    excel_file = '/Users/charly.rosero/Apps/Global80One/data/clasess/GOne80 Class Name Changes.xlsx'  # Cambia esto a la ruta correcta
    csv_file = '/Users/charly.rosero/Apps/Global80One/data/clasess/QuickBookClassess_2023-08-19_0853.csv'  # Cambia esto a la ruta correcta

    processor = DataProcessor(excel_file, csv_file)
    processor.load_excel()
    processor.load_csv()
    processor.merge_and_extract()
    processor.export_clasess_csv()
    print(processor.merged_data.count())

    processor.merged_data.to_csv(
    f"/Users/charly.rosero/Apps/Global80One/data/output/new_clasess.csv",
    encoding="utf-8",
    index=False,
    header=True,
)
    #print(record_ids)

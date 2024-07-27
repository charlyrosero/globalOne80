class FileManager:
    def __init__(self, file_name):
        self.file_name = file_name

    def read_file(self):
        try:
            with open(self.file_name, 'r') as file:
                data = file.read()
            return data
        except FileNotFoundError:
            print("El archivo no existe.")
            return None

    def write_file(self, data):
        try:
            with open(self.file_name, 'w') as file:
                file.write(data)
            print("Datos escritos en el archivo.")
        except Exception as e:
            print("Error al escribir en el archivo:", e)

class DataManager:
    def __init__(self, data):
        self.data = data

    def process_data(self):
        # Procesamiento de datos
        processed_data = self.data.upper()
        return processed_data

# Uso de las clases
file_manager = FileManager("datos.txt")
data = file_manager.read_file()

if data:
    data_manager = DataManager(data)
    processed_data = data_manager.process_data()

    # Escribir los datos procesados en un nuevo archivo
    new_file_manager = FileManager("datos_procesados.txt")
    new_file_manager.write_file(processed_data)

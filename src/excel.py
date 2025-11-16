import openpyxl
import datetime


class ExcelEditor:
    def __init__(self, file_path: str) -> None:
        self.file_path = file_path
        self.actualData = ""
        self.sheet = None
        self.date = datetime.datetime.now().date()

        try:
            self.workbook = openpyxl.load_workbook(file_path)

        except FileNotFoundError:
            print(f"Error: The file '{file_path}' was not found.")
            self.workbook = None
        except Exception as e:
            print(f"An error occurred while loading the workbook: {e}")
            self.workbook = None

    def save(self) -> None:
        if self.workbook:
            try:
                self.workbook.save(self.file_path)
                print(f"Workbook '{self.file_path}' saved successfully.")
            except Exception as e:
                print(f"An error occurred while saving the workbook: {e}")
        else:
            print("No workbook loaded to save.")

    def pase_lista(self, value: str):
        self.actualData = value

        names_column = "B"

        if not self.workbook:
            print("No workbook loaded.")
            return

        try:
            self.sheet = self.workbook.active  # ✅ Asignar la hoja antes de usarla
            counter_row = 2
            counter_column = 3
            max_row = self.sheet.max_row
            max_column = self.sheet.max_column

            # print(max_column)

            while counter_column <= max_column:
                header_value = self.sheet.cell(row=1, column=counter_column).value

                # Normalizar tipo de dato
                if isinstance(header_value, datetime.datetime):
                    header_value = header_value.date()
                elif isinstance(header_value, str):
                    try:
                        header_value = datetime.date.fromisoformat(header_value)
                    except ValueError:
                        pass  # no pasa nada si no es una fecha válida

                if header_value is None or header_value == "":
                    # crear nueva columna si no hay valor
                    self.sheet.cell(row=1, column=counter_column).value = self.date
                    print(
                        f"📋 Nueva columna para la fecha '{self.date}' creada en la columna {counter_column}."
                    )
                    self.save()
                    break

                if header_value == self.date:
                    print(
                        f"📋 Columna para la fecha '{self.date}' ya existe en la columna {counter_column}."
                    )
                    break

                counter_column += 1

            while counter_row <= max_row:
                cell_value = self.sheet[f"{names_column}{counter_row}"].value
                asist = self.sheet.cell(counter_row, counter_column).value

                if cell_value is None or cell_value == "":
                    print(f"⚠️ Fila {counter_row} vacía. Agregando '{value}'...")
                    self.sheet[f"A{counter_row}"] = value
                    self.sheet.cell(counter_row, counter_column).value = 1
                    self.save()
                    return

                if asist is None or asist == "":
                    self.sheet.cell(counter_row, counter_column).value = 0

                if cell_value == value:
                    print(
                        f"📋 '{value}' ya existe en la fila {counter_row}. Marcando asistencia..."
                    )
                    self.sheet.cell(counter_row, counter_column).value = 1
                    self.save()
                    return
                counter_row += 1

            # Si no se encontró, agregar al final
            max_row += 1
            self.sheet[f"A{max_row}"] = value
            self.sheet[f"B{max_row}"] = 1
            print(f"✅ '{value}' agregado en la fila {max_row}.")
            self.save()

        except Exception as e:
            print(f"⚠️ Error al escribir en el workbook: {e}")


def edit_excel_file(filename, sheet_name, cell, new_value):
    """
    This function opens an Excel file, edits a specific cell, and saves the changes.

    Args:
        filename (str): The path to the Excel file.
        sheet_name (str): The name of the sheet to edit.
        cell (str): The cell to edit (e.g., "A1").
        new_value: The new value to write to the cell.
    """
    try:
        # Load the workbook
        workbook = openpyxl.load_workbook(filename)

        # Select the sheet
        sheet = workbook[sheet_name]

        # Modify the cell
        sheet[cell] = new_value

        # Save the workbook
        workbook.save(filename)
        print(f"Successfully edited {filename}")

    except FileNotFoundError:
        print(f"Error: The file '{filename}' was not found.")
    except KeyError:
        print(f"Error: The sheet '{sheet_name}' was not found in '{filename}'.")
    except Exception as e:
        print(f"An error occurred: {e}")


if __name__ == "__main__":
    # Example usage:
    # Create a dummy excel file first for testing
    try:
        workbook = openpyxl.Workbook()
        sheet = workbook.active
        sheet.title = "Sheet1"
        sheet["A1"] = "Hello"
        sheet["B1"] = "World"

        workbook.save("example.xlsx")
        print("Created 'example.xlsx' for demonstration.")
    except Exception as e:
        print(f"Could not create dummy excel file: {e}")

    # edit_excel_file("example.xlsx", "Sheet1", "A1", "New Value")

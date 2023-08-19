
import pyfiglet
from calendar import *

str = input("ingresa la palabra")
font=pyfiglet.figlet_format(str)
print(font)

year = int(input('Ingrese el Año: '))
print(calendar(year, 2, 1, 8, 4))
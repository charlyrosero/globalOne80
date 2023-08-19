import requests
import unittest



def getCapitalCity(country):
    # Write your code here
    api_url = requests.get("https://jsonmock.hackerrank.com/api/countries?name="+country)
    data = api_url.json()
    capital = data['data']

    if len(capital) == 0 :
        return "-1"    
    else:
        return str(capital[0]['capital'])

print(getCapitalCity('Oceania'))

#assert(getCapitalCity('colombia')=='Bogotá')
#assert(getCapitalCity('Oceania')=='-1')


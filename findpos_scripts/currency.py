import requests
import base64
from functions import connect_to_db

conn = connect_to_db('findpos')
cursor = conn.cursor()


account_id = "xxxxx" # the actual api credentials removed!
api_key = "xxxxx"

auth_str = f"{account_id}:{api_key}"
auth_bytes = auth_str.encode("utf-8")
auth_b64 = base64.b64encode(auth_bytes).decode("utf-8")

headers = {
    "Authorization": f"Basic {auth_b64}",
}
select_query = '''SELECT `currency_code`, `us_factor`, `eu_factor`  FROM blog_currency;'''
cursor.execute(select_query)
rows = cursor.fetchall()
data = []
for row in rows:
    data.append((row[0], row[1], row[2]))
for key in data:
    if key[0] == 'ZZZ':
        continue
    code = key[0]
    mid_usd = key[1]
    mid_eur = key[2]
    try:
        url = f'https://xecdapi.xe.com/v1/historic_rate.json/?from={code}&to=USD,EUR&amount=1'
        res = requests.get(url, headers=headers)
        response_data = res.json()
        if res.status_code == 200:
            for currency_data in response_data['to']:
                if currency_data['quotecurrency'] == 'EUR':
                    mid_eur = currency_data['mid']
                elif currency_data['quotecurrency'] == 'USD':
                    mid_usd = currency_data['mid']

            us_factor = "{:.11f}".format(mid_usd)
            eu_factor = "{:.11f}".format(mid_eur)
            update_query = f'''UPDATE `blog_currency` SET `us_factor`={us_factor},`eu_factor`={eu_factor} WHERE `currency_code` = "{code}"'''
            cursor.execute(update_query)
            conn.commit()
            print(code, us_factor, eu_factor)
    except Exception as e:
        print("Error:", e)


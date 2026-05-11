from bs4 import BeautifulSoup
import requests
from datetime import datetime
from functions import connect_to_db, compare_time
import pickle


def find_time(div_element):
    time_tag = div_element.find('time')
    if time_tag:
        return time_tag.text.strip()
    return None


def convert_date(date_string):
    datetime_obj = datetime.strptime(date_string, '%B %d, %Y')
    date = datetime_obj.strftime('%Y-%m-%d')
    return date


with open('scholarshipscorner_last_date.pkl', 'rb') as f:
    last = pickle.load(f)
max = last
conn = connect_to_db('raw_data')
cursor = conn.cursor()

select_query = '''SELECT `page_link` FROM scholarshipscorner;'''
cursor.execute(select_query)
rows = cursor.fetchall()
pages = set()
for row in rows:
    pages.add(row[0])



for i in range(100):
    flag = 1
    print(f'page{i + 1}')
    url = f"https://scholarshipscorner.website/scholarships/page/{i + 1}/"
    source = requests.get(url)
    soup = BeautifulSoup(source.text, 'html.parser')
    mydiv = soup.find_all("div", {"class": "item-details"})

    for div in mydiv:
        new = convert_date(find_time(div))
        if compare_time(new, last):
            if compare_time(new, max):
                max = new
                print(max)
            try:
                links = div.findAll('a')
                url = links[0]['href']
                source_in = requests.get(url)
                soup_in = BeautifulSoup(source_in.text, 'html.parser')
                btn = soup_in.find_all('a', {"class": "btn_green"})
                data = []
                for nested_soup in soup_in.find_all("div", {"class": "tdb-block-inner td-fix-index"}):
                    data = data + nested_soup.find_all('li')
                text = ""
                for line in data:
                    text += (str(line.text) + '\n')
                ref = btn[0]['href']
                if url not in pages:
                    insert_query = "INSERT INTO scholarshipscorner(data, page_link, reference_link) VALUES (%s, %s, %s)"
                    cursor.execute(insert_query, (text, url, ref))
                    conn.commit()
                    print('successful!\n')
                else:
                    print('post already exist')
            except Exception as e:
                print(f"Error passed: {str(e)}\n")
        else:
            print('all checked!')
            flag = 0
            break
    if not flag:
        break

with open('scholarshipscorner_last_date.pkl', 'wb') as f:
    pickle.dump(max, f)

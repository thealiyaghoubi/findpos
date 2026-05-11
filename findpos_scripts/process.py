import spacy
from functions import auto_create, get_token, connect_to_db, extract_entities_from_text, find_entities, check_amount, \
    check_currency


def fund_expand(fund, text):
    start = text.find(fund)
    end = start + len(fund)
    if start < 10 or len(text) < 40:
        return fund
    return text[start - 10:end + 10]


tables = ['scholarshipdb', 'scholarshipscorner', 'scholars4dev', ]
status = 0
post_status = True
nlp = spacy.load("final_model_5")
nlp2 = spacy.load("final_model_6")
conn = connect_to_db('findpos')
cursor = conn.cursor()
select_query = f'''SELECT id, currency_code, country FROM blog_currency;'''
cursor.execute(select_query)
rows = cursor.fetchall()
currencies = []
for row in rows:
    currencies.append((row[0], row[1], row[2]))

for table in tables:
    print(table)
    conn = connect_to_db('raw_data')
    cursor = conn.cursor()
    select_query = f'''SELECT id, data, reference_link, status FROM {table} WHERE status = {status};'''
    cursor.execute(select_query)
    rows = cursor.fetchall()

    user = {
        'username': 'admin',
        'password': 'admin'
    }

    login_url = 'http://localhost:8080/api-token-auth/'
    token = get_token(user, login_url)

    for row in rows:
        id_ = row[0]
        post_text = row[1]
        reference = row[2]

        university, degree, field = find_entities(nlp, post_text)
        result = extract_entities_from_text(post_text, nlp2)
        title, country, fund = result.get("ORG", "Unknown"), result.get("GPE", "Unknown"), result.get("MONEY",
                                                                                                      "Unknown")
        degree_index = {
            'PhD': 2,
            'Bachelor': 3,
            'Master': 4,
            'Diploma': 5,
            'Undergraduate': 6,
            'Postgraduate': 7
        }

        countries = [
            "Unknown", "Afghanistan", "Albania", "Algeria", "Andorra", "Angola", "Antigua and Barbuda", "Argentina",
            "Armenia", "Austria", "Azerbaijan", "Bahrain", "Bangladesh", "Barbados", "Belarus", "Belgium", "Belize",
            "Benin", "Bhutan", "Bolivia", "Bosnia and Herzegovina", "Botswana", "Brazil", "Brunei", "Bulgaria",
            "Burkina Faso", "Burundi", "Cabo Verde", "Cambodia", "Cameroon", "Canada", "Central African Republic",
            "Chad",
            "Channel Islands", "Chile", "China", "Colombia", "Comoros", "Congo", "Costa Rica", "Côte d'Ivoire",
            "Croatia",
            "Cuba", "Cyprus", "Czech Republic", "Denmark", "Djibouti", "Dominica", "Dominican Republic", "DR Congo",
            "Ecuador", "Egypt", "El Salvador", "Equatorial Guinea", "Eritrea", "Estonia", "Eswatini", "Ethiopia",
            "Faeroe Islands", "Finland", "France", "French Guiana", "Gabon", "Gambia", "Georgia", "Germany", "Ghana",
            "Gibraltar", "Greece", "Grenada", "Guatemala", "Guinea", "Guinea-Bissau", "Guyana", "Haiti", "Holy See",
            "Honduras", "Hong Kong", "Hungary", "Iceland", "India", "Indonesia", "Iran", "Iraq", "Ireland",
            "Isle of Man",
            "Israel", "Italy", "Jamaica", "Japan", "Jordan", "Kazakhstan", "Kenya", "Kuwait", "Kyrgyzstan", "Laos",
            "Latvia",
            "Lebanon", "Lesotho", "Liberia", "Libya", "Liechtenstein", "Lithuania", "Luxembourg", "Macao", "Madagascar",
            "Malawi", "Malaysia", "Maldives", "Mali", "Malta", "Mauritania", "Mauritius", "Mayotte", "Mexico",
            "Moldova",
            "Monaco", "Mongolia", "Montenegro", "Morocco", "Mozambique", "Myanmar", "Namibia", "Nepal", "Netherlands",
            "Nicaragua", "Niger", "Nigeria", "North Korea", "North Macedonia", "Norway", "Oman", "Pakistan", "Panama",
            "Paraguay", "Peru", "Philippines", "Poland", "Portugal", "Qatar", "Réunion", "Romania", "Russia", "Rwanda",
            "Saint Helena", "Saint Kitts and Nevis", "Saint Lucia", "Saint Vincent and the Grenadines", "San Marino",
            "Sao Tome & Principe", "Saudi Arabia", "Senegal", "Serbia", "Seychelles", "Sierra Leone", "Singapore",
            "Slovakia",
            "Slovenia", "Somalia", "South Africa", "South Korea", "South Sudan", "Spain", "Sri Lanka",
            "State of Palestine",
            "Sudan", "Suriname", "Sweden", "Switzerland", "Syria", "Taiwan", "Tajikistan", "Tanzania", "Thailand",
            "The Bahamas", "Timor-Leste", "Togo", "Trinidad and Tobago", "Tunisia", "Turkey", "Turkmenistan", "Uganda",
            "Ukraine", "United Arab Emirates", "United Kingdom", "United States", "Uruguay", "Uzbekistan", "Venezuela",
            "Vietnam", "Western Sahara", "Yemen", "Zambia", "Zimbabwe"
        ]

        if fund == 'Unknown':
            money = 0
            currency = 1
        else:
            fund_expanded = fund_expand(fund, post_text)
            currency = check_currency(fund_expanded, currencies)
            money = check_amount(fund)

        if degree:
            degree = [degree_index[i] for i in degree]
        else:
            degree = [1]
        if not field:
            field = 'Unknown'
        if not university:
            university = 'Unknown'

        if country in countries:
            country = countries.index(country) + 1
        else:
            country = 1

        post = {
            "title": title,
            "content": post_text,
            "university": university,
            "field": field,
            "money": money,
            "currency": currency,
            "status": post_status,
            "author": 1,
            "country": country,
            "degree": degree,
            "reference": reference,
            "raw_data_id": id_
        }

        post_url = 'http://localhost:8080/autocreate/'
        res = auto_create(post, token, post_url)
        if str(res[0]) == '201':
            print(reference, 'added!')
            update_query = f'''UPDATE `{table}` SET `status`=1 WHERE `id`="{id_}";'''
            cursor.execute(update_query)
            conn.commit()
        else:
            update_query = f'''UPDATE `{table}` SET `status`=2 WHERE `id`="{id_}";'''
            cursor.execute(update_query)
            conn.commit()
            print(res[0], res[1])

        print('--------------------------')

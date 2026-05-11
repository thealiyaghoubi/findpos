from datetime import datetime
import requests
import mysql.connector
import Levenshtein
import re
from spacy.tokens import Token


def check_amount(data):
    data = data.replace(',', '')
    pattern = r"\d+"
    matches = re.findall(pattern, data)
    integers = [int(match) for match in matches]
    if not len(integers):
        return 0
    if len(integers) > 2:
        return integers[0]
    return int(sum(integers) / len(integers))


def extract_entities_from_text(input_text, nlp):
    Token.set_extension('in_coref', default=False, force=True)

    def get_coreference_span(token):
        if token._.in_coref:
            return token._.coref_clusters[0].main

        return token

    # Process the text with spaCy to obtain entities and their labels
    doc = nlp(input_text)

    # Coreference resolution
    resolved_text = " ".join([get_coreference_span(token).text for token in doc])
    doc = nlp(resolved_text)
    # Choose the most representative word for each label
    entities = {}
    for ent in doc.ents:
        label = ent.label_
        if label in ["ORG", "GPE", "MONEY"]:
            if label not in entities:
                entities[label] = []

            entities[label].append(ent.text)

    # Choose the most representative entity for each label based on the resolved text
    chosen_entities = {}
    for label, candidate_entities in entities.items():
        # For simplicity, just choose the first entity as the most representative one
        # You may use more advanced methods based on your data and requirements
        chosen_entities[label] = candidate_entities[0] if candidate_entities else "Not Found"

    # Return the extracted entities
    return chosen_entities


def find_similarity(input_string, tags):
    best_similarity = None
    best_tag = None

    for tag in tags:
        similarity = 1 - Levenshtein.distance(input_string.lower(), tag.lower()) / max(len(input_string), len(tag))

        if best_similarity is None or similarity > best_similarity:
            best_similarity = similarity
            best_tag = tag
    if best_similarity < 0.51:
        return 0, None
    return best_similarity, best_tag


def compare_time(new_date, last_date):
    date1 = datetime.strptime(new_date, "%Y-%m-%d").date()
    date2 = datetime.strptime(last_date, "%Y-%m-%d").date()
    return date1 >= date2


def get_token(user, login_url):
    response = requests.post(login_url, user)
    if response.status_code == 200:
        return response.json().get('token')
    return None


def auto_create(post, token, post_url):
    headers = {
        'Authorization': f'Token {token}',
        'Content-Type': 'application/json',
    }
    response = requests.post(post_url, json=post, headers=headers)
    return response.status_code, response.json()


def check_currency(text, currency_data):
    values_found = None
    if '€' in text:
        text = 'EUR'
    elif '$' in text:
        text = 'USD'
    elif '¥' in text:
        text = 'JPY'
    elif '£' in text:
        text = 'GBP'
    for values in currency_data:
        if values[1] in text:
            values_found = values[0]
            break
    if values_found:
        return values_found
    return 1


def connect_to_db(db_name):
    host = "localhost"
    user = "root"
    password = ""
    database = db_name

    connection = mysql.connector.connect(
        host=host,
        user=user,
        password=password,
        database=database
    )
    if connection.is_connected():
        return connection

    return "Failed to connect to MySQL database!"


def find_degree(text):
    text = text.lower()
    d = ['PhD',
         'Bachelor',
         'Master',
         'Diploma',
         'Undergraduate',
         'Postgraduate']
    if 'degree' in text:
        text = text.replace('degree', '')
    if 'phd' in text or 'doctor' in text:
        return d[0]
    elif 'bachelor' in text:
        return d[1]
    elif 'master' in text:
        return d[2]
    elif 'diplom' in text:
        return d[3]
    elif 'undergrad' in text or 'under grad' in text:
        return d[4]
    elif 'postgrad' in text or 'post grad' in text:
        return d[5]
    return find_similarity(text, d)[1]


def find_entities(nlp, post_text):
    entities_by_label = {}
    doc = nlp(post_text)
    for ent in doc.ents:
        label = ent.label_
        if label not in entities_by_label:
            entities_by_label[label] = ent.text
        else:
            # Calculate the semantic similarity of the current entity with the existing one
            existing_entity = entities_by_label[label]
            existing_entity_vector = nlp(existing_entity).vector
            current_entity_vector = ent.vector
            similarity_existing = existing_entity_vector.dot(current_entity_vector)

            # If the current entity is more semantically similar, replace the existing one
            if similarity_existing < 0.7:  # You can adjust the similarity threshold as needed
                entities_by_label[label] = ent.text

    us, fd = None, None
    dg = set()
    for ent in doc.ents:
        if ent.label_ == 'DEGREE':
            degree = find_degree(ent.text)
            if degree:
                dg.add(degree)
        elif ent.label_ == 'UNIVERSITY' and 'university' in ent.text.lower() and not us:
            us = ent.text

    for label, text in entities_by_label.items():
        if label == 'FIELD':
            fd = text
        elif label == 'UNIVERSITY' and 'university' in text.lower():
            us = text
        elif label == 'UNIVERSITY' and not us:
            us = text

    return us, dg, fd

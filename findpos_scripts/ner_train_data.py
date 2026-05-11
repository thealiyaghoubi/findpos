import mysql.connector
import pickle
import random
import re
import csv

# counter = 530

host = "localhost"
user = "root"
password = ""
database = "ner"

connection = mysql.connector.connect(
    host=host,
    user=user,
    password=password,
    database=database
)
if connection.is_connected():
    print("Connected to MySQL database.")
    cursor = connection.cursor()
    insert_query = '''INSERT INTO data (`text`) VALUES (%s)'''
else:
    print("Failed to connect to MySQL database!")

categories = ["UNIVERSITY", "DEGREE", "FIELD"]

# fhandle1 = open("ner_raw_data_531_to_6143.txt", 'r', encoding='utf-8', errors='replace')
##########################################################################
# csv_file_path = 'dataset_twitter-scraper_2023-05-13_05-24-38-946.csv'
# with open(csv_file_path, 'r', newline='', encoding='utf-8', errors='replace') as file:
#     reader = csv.DictReader(file)
#     for row in reader:
#         tweet = row['full_text']
#         fhandle.append(tweet.strip())
#         counter = 0
# def remove_empty_lines(large_string):#     lines = iter(large_string.splitlines())
#     for line in lines:
#         if line.strip():
#             yield line.strip()
###########################################

counter=915
with open('ner.pkl', "rb") as file:
    loaded_data = pickle.load(file)
data = loaded_data[counter:]
for line in data:
    index = loaded_data.index(line)
    if line:
        line = line.strip()
        end_of_main_text = line.find('",')
        main_text = line[2:end_of_main_text]
        entity = []
        added_entity = []
        while 1:
            print(str(index+1) + ". " + main_text)
            try:
                word = input("word: ").lower()
                start_index = main_text.lower().find(word)
                end_index = start_index + len(word)
                result = (start_index, end_index)
                if word == '0' or word == '1' or word == '00':
                    break
                elif start_index == -1:
                    print(f'"{word}" dose not exist in the text!\n')
                    continue
                elif not word:
                    continue
                category = input("1. University\n2. Degree\n3. Field\n")
                entity_name = categories[int(category) - 1]
                if word not in added_entity:
                    entity.append((start_index, end_index, entity_name))
                    added_entity.append(word)
                else:
                    print("entity is already exist!\n")
            except Exception as e:
                print(str(e)+"\n")
        entities = {"entities": entity}
        record = f'''("{main_text}", {entities})'''
        if word == '00':
            add = 'n'
        else:
            add = input(f"{record}\nWant to add this record? (Y/N) ")
        if not add.lower() == 'n':
            cursor.execute(insert_query, (record,))
            connection.commit()
            print("Value inserted successfully!\n")

cursor.close()
connection.close()

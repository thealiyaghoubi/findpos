import random
import pickle
import spacy
from spacy.util import minibatch
from spacy.training.example import Example

with open('data_t5.pkl', 'rb') as file:
  loaded_data = pickle.load(file)

nlp = spacy.blank("en")

ner_train_data = []
for text, annotations in loaded_data:
    doc = nlp.make_doc(text)
    tags = spacy.training.offsets_to_biluo_tags(doc, annotations["entities"])
    print(f"Tags for text: {tags}")

    example = Example.from_dict(doc, annotations)
    ner_train_data.append(example)

ner = nlp.add_pipe("ner")
ner.add_label("DEGREE")
ner.add_label("UNIVERSITY")
ner.add_label("FIELD")

nlp.begin_training()

epochs = 10
batch_size = 8

for epoch in range(epochs):
    random.shuffle(ner_train_data)
    batches = minibatch(ner_train_data, size=batch_size)
    for batch in batches:
        nlp.update(batch, drop=0.5, losses={})

model_save_path = 'final_model_5'
nlp.to_disk(model_save_path)

print("Model trained and saved successfully.")

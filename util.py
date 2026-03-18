import os
import pickle
import numpy as np
import tkinter as tk
from tkinter import messagebox
import face_recognition
import datetime 
def get_button(window, text, color, command, fg='white'):
    button = tk.Button(
                        window,
                        text=text,
                        activebackground="black",
                        activeforeground="white",
                        fg=fg,
                        bg=color,
                        command=command,
                        height=2,
                        width=20,
                        font=('Helvetica bold', 20)
                    )
    return button

def get_img_label(window):
    label = tk.Label(window)
    label.grid(row=0, column=0)
    return label

def get_text_label(window, text):
    label = tk.Label(window, text=text)
    label.config(font=("sans-serif", 21), justify="left")
    return label

def get_entry_text(window):
    inputtxt = tk.Text(window,
                       height=2,
                       width=15, font=("Arial", 32))
    return inputtxt

def msg_box(title, description):
    messagebox.showinfo(title, description)

def recognize(img, db_path, attempts=3, tolerance=0.6):
    for _ in range(attempts):
        embeddings_unknown = face_recognition.face_encodings(img)
        if len(embeddings_unknown) > 0:
            embeddings_unknown = embeddings_unknown[0]
            break
    else:
        return 'no_persons_found'

    db_dir = sorted(os.listdir(db_path))
    known_encodings = []
    known_names = []

    for file_name in db_dir:
        path_ = os.path.join(db_path, file_name)
        with open(path_, 'rb') as file:
            embeddings = pickle.load(file)

        known_encodings.append(embeddings)
        known_names.append(file_name[:-7])

    if len(known_encodings) == 0:
        return 'no_users_in_db'

    distances = face_recognition.face_distance(known_encodings, embeddings_unknown)
    best_match_index = np.argmin(distances)
    best_distance = distances[best_match_index]

    if best_distance < tolerance:
        return known_names[best_match_index]
    else:
        return 'unknown_person'

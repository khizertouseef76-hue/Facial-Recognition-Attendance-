import os
import pickle
import cv2
import numpy as np
from PIL import Image, ImageTk
import face_recognition
import customtkinter as ctk
import util
from attendance import mark_attendance
import datetime

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class App:
    def __init__(self):
        self.main_window = ctk.CTk()
        self.main_window.title("Face Recognition Attendance")
        self.main_window.geometry("1200x640")
        self.main_window.resizable(False, False)

        self.title = ctk.CTkLabel(master=self.main_window, text="Face Recognition Attendance System", font=("Helvetica", 24, "bold"))
        self.title.pack(pady=(12, 6))

        self.main_frame = ctk.CTkFrame(master=self.main_window, corner_radius=12)
        self.main_frame.pack(fill="both", expand=True, padx=16, pady=12)

        self.left_frame = ctk.CTkFrame(master=self.main_frame, corner_radius=10)
        self.left_frame.pack(side="left", padx=18, pady=18, fill="both", expand=True)

        self.webcam_label = ctk.CTkLabel(master=self.left_frame, text="")
        self.webcam_label.pack(padx=10, pady=10, expand=True)

        self.right_frame = ctk.CTkFrame(master=self.main_frame, width=320, corner_radius=10)
        self.right_frame.pack(side="right", padx=18, pady=18, fill="y")

        self.login_btn = ctk.CTkButton(master=self.right_frame, text="Login", width=220, height=50, command=self.login)
        self.login_btn.pack(pady=(24, 8))

        self.logout_btn = ctk.CTkButton(master=self.right_frame, text="Logout", width=220, height=50, command=self.logout)
        self.logout_btn.pack(pady=8)

        self.register_btn = ctk.CTkButton(master=self.right_frame, text="Register New User", width=220, height=50, command=self.register_new_user)
        self.register_btn.pack(pady=8)

        self.status_label = ctk.CTkLabel(master=self.right_frame, text="Status: Ready", anchor="w")
        self.status_label.pack(pady=(20, 6), padx=12, fill="x")

        self.last_recognized_label = ctk.CTkLabel(master=self.right_frame, text="Last: -", anchor="w")
        self.last_recognized_label.pack(pady=6, padx=12, fill="x")

        self.db_dir = './db'
        if not os.path.exists(self.db_dir):
            os.mkdir(self.db_dir)

        self.log_path = './log.txt'
        self.add_webcam(self.webcam_label)

    def add_webcam(self, label):
        if 'cap' not in self.__dict__:
            self.cap = cv2.VideoCapture(0)
        self._label = label
        self.process_webcam()

    def process_webcam(self):
        ret, frame = self.cap.read()
        if ret:
            self.most_recent_capture_arr = frame
            img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            pil = Image.fromarray(img_rgb)
            imgtk = ImageTk.PhotoImage(image=pil)
            self._label.imgtk = imgtk
            self._label.configure(image=imgtk)
        self._label.after(20, self.process_webcam)

    def _ensure_frame(self):
        if not hasattr(self, "most_recent_capture_arr"):
            util.msg_box("No Frame", "Camera not ready yet. Try again in a second.")
            return False
        return True

    def login(self):
        if not self._ensure_frame():
            return
        self.status_label.configure(text="Status: Recognizing...")
        name = util.recognize(self.most_recent_capture_arr, self.db_dir)
        if name in ['unknown_person', 'no_persons_found', 'no_users_in_db']:
            util.msg_box('Oops...', 'Unknown user. Please register new user or try again.')
            self.status_label.configure(text="Status: Unknown user")
            self.last_recognized_label.configure(text="Last: Unknown")
        else:
            util.msg_box('Welcome back!', f'Welcome, {name}.')
            self.status_label.configure(text=f"Status: Welcome, {name}")
            with open(self.log_path, 'a') as f:
                f.write(f'{name},{datetime.datetime.now()},in\n')
            marked = mark_attendance(name)
            if marked:
                self.last_recognized_label.configure(text=f"Last: {name} (marked)")
            else:
                self.last_recognized_label.configure(text=f"Last: {name} (already)")

    def logout(self):
        if not self._ensure_frame():
            return
        self.status_label.configure(text="Status: Recognizing...")
        name = util.recognize(self.most_recent_capture_arr, self.db_dir)
        if name in ['unknown_person', 'no_persons_found', 'no_users_in_db']:
            util.msg_box('Oops...', 'Unknown user. Please register new user or try again.')
            self.status_label.configure(text="Status: Unknown user")
            self.last_recognized_label.configure(text="Last: Unknown")
        else:
            util.msg_box('Goodbye!', f'Goodbye, {name}.')
            self.status_label.configure(text=f"Status: Goodbye, {name}")
            with open(self.log_path, 'a') as f:
                f.write(f'{name},{datetime.datetime.now()},out\n')
            marked = mark_attendance(name)
            if marked:
                self.last_recognized_label.configure(text=f"Last: {name} (marked)")
            else:
                self.last_recognized_label.configure(text=f"Last: {name} (already)")

    def register_new_user(self):
        if not self._ensure_frame():
            return

        recognized_name = util.recognize(self.most_recent_capture_arr, self.db_dir)
        if recognized_name not in ['unknown_person', 'no_persons_found', 'no_users_in_db']:
            util.msg_box("Already Registered", f"You are already registered as '{recognized_name}'.")
            return
        elif recognized_name == 'no_persons_found':
            util.msg_box("No face detected", "Please position your face in front of the camera and try again.")
            return

        reg = ctk.CTkToplevel(self.main_window)
        reg.title("Register New User")
        reg.geometry("900x520")
        reg.resizable(False, False)

        preview_frame = ctk.CTkFrame(master=reg, corner_radius=8)
        preview_frame.pack(side="left", padx=16, pady=16, fill="both", expand=True)

        preview_label = ctk.CTkLabel(master=preview_frame, text="")
        preview_label.pack(padx=10, pady=10, expand=True)

        img_rgb = cv2.cvtColor(self.most_recent_capture_arr, cv2.COLOR_BGR2RGB)
        pil = Image.fromarray(img_rgb)
        imgtk = ImageTk.PhotoImage(image=pil)
        preview_label.imgtk = imgtk
        preview_label.configure(image=imgtk)
        self.register_new_user_capture = self.most_recent_capture_arr.copy()

        form_frame = ctk.CTkFrame(master=reg, corner_radius=8, width=260)
        form_frame.pack(side="right", padx=12, pady=12, fill="y")

        label = ctk.CTkLabel(master=form_frame, text="Enter username:", anchor="w")
        label.pack(pady=(20, 6), padx=12, fill="x")

        entry = ctk.CTkEntry(master=form_frame, placeholder_text="username")
        entry.pack(pady=6, padx=12, fill="x")

        def accept_action():
            name = entry.get().strip()
            if name == "":
                util.msg_box("Error", "Please type a username.")
                return

            filepath = os.path.join(self.db_dir, f"{name}.pickle")
            if os.path.exists(filepath):
                util.msg_box("Already Registered", f"User '{name}' is already registered.")
                return

            encs = face_recognition.face_encodings(self.register_new_user_capture)
            if not encs:
                util.msg_box("No face", "No face detected in the capture. Try again with better lighting/position.")
                return

            embeddings = encs[0]
            with open(filepath, "wb") as f:
                pickle.dump(embeddings, f)

            util.msg_box("Success", f"User '{name}' registered successfully!")
            reg.destroy()

        accept_btn = ctk.CTkButton(master=form_frame, text="Save User", width=180, command=accept_action)
        accept_btn.pack(pady=(28, 6))

        cancel_btn = ctk.CTkButton(master=form_frame, text="Cancel", width=180, fg_color="transparent", command=reg.destroy)
        cancel_btn.pack(pady=6)

    def start(self):
        self.main_window.mainloop()

if __name__ == "__main__":
    app = App()
    app.start()
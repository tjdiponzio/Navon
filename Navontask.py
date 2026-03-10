import tkinter as tk
from tkinter import messagebox
import time
import random
import os
import sys


# --- Helper for finding files ---
def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


base_conditions = [
    ("dis1.png", "n", "Distractor"), ("dis2.png", "n", "Distractor"),
    ("dis3.png", "n", "Distractor"), ("dis4.png", "n", "Distractor"),
    ("dis5.png", "n", "Distractor"), ("dis6.png", "n", "Distractor"),
    ("global1.png", "y", "Global"), ("local1.png", "y", "Local"),
    ("global2.png", "y", "Global"), ("local2.png", "y", "Local"),
    ("global3.png", "y", "Global"), ("local3.png", "y", "Local")
]
trials = base_conditions * 4
random.shuffle(trials)


class EmotionExperiment:
    def __init__(self, root):
        self.root = root
        self.root.title("Navon Task")
        self.root.attributes("-fullscreen", True)  # Fullscreen for better focus
        self.root.configure(bg="black")

        self.results = []
        self.trial_index = 0
        self.start_time = 0
        self.is_accepting_input = False
        self.experiment_started = False
        self.timeout_id = None

        # --- Constants ---
        self.TIME_LIMIT = 1250  # 1.25 seconds
        self.ACC_BLUE = "#0072B2"
        self.ACC_YELLOW = "#F0E442"
        self.ACC_ORANGE = "#E69F00"
        self.ACC_WHITE = "#FFFFFF"
        self.ACC_CORRECT = "#009E73"
        self.ACC_INCORRECT = "#D55E00"

        self.images = {}
        for stim, _, _ in base_conditions:
            if stim not in self.images:
                try:
                    path = resource_path(stim)
                    if os.path.exists(path):
                        full_img = tk.PhotoImage(file=path)
                        self.images[stim] = full_img.subsample(2, 2)
                except Exception as e:
                    print(f"Warning: Could not load {stim}. Error: {e}")

        self.display_label = tk.Label(
            root,
            text="NAVON TASK\n\nLook for a Big or Small T\nIf T: Press 'Y' (Green)\nNo T: Press 'N' (Red)\n\nTime Limit: 1.25 seconds\n\nPress any key to begin.",
            fg=self.ACC_WHITE, bg="black", font=("Arial", 28), wraplength=1000
        )
        self.display_label.pack(expand=True)

        self.root.bind("<Key>", self.process_keypress)

    def process_keypress(self, event):
        key = event.char.lower()

        if key == 'q':
            if self.timeout_id: self.root.after_cancel(self.timeout_id)
            self.end_experiment()
            return

        if not self.experiment_started:
            self.experiment_started = True
            self.run_next_trial()
            return

        if self.is_accepting_input:
            response = None
            if key in ['y', 'i']:
                response = 'y'
            elif key in ['n', 'g']:
                response = 'n'

            if response:
                if self.timeout_id: self.root.after_cancel(self.timeout_id)

                rt = (time.time() - self.start_time) * 1000
                _, correct_key, cond = trials[self.trial_index]

                accuracy = 1 if response == correct_key else 0
                self.results.append((cond, rt, accuracy))
                self.is_accepting_input = False
                self.trial_index += 1
                self.show_feedback(accuracy)

    def handle_timeout(self):
        if self.is_accepting_input:
            _, _, cond = trials[self.trial_index]
            self.results.append((cond, self.TIME_LIMIT, 0))
            self.is_accepting_input = False
            self.trial_index += 1

            self.display_label.config(image="", text="TOO SLOW!", fg=self.ACC_INCORRECT, font=("Arial", 40, "bold"))
            self.root.after(800, self.run_next_trial)

    def show_feedback(self, accuracy):
        if accuracy == 1:
            text, color = "CORRECT", self.ACC_CORRECT
        else:
            text, color = "INCORRECT", self.ACC_INCORRECT

        self.display_label.config(image="", text=text, fg=color, font=("Arial", 40, "bold"))
        self.root.after(500, self.run_next_trial)

    def run_next_trial(self):
        if self.trial_index >= len(trials):
            self.end_experiment()
            return

        self.display_label.config(image="", text="+", font=("Arial", 80), fg=self.ACC_WHITE)
        self.root.after(700, self.show_stimulus)

    def show_stimulus(self):
        stim_file, _, _ = trials[self.trial_index]
        if stim_file in self.images:
            self.display_label.config(image=self.images[stim_file], text="")
        else:
            self.display_label.config(text="[IMAGE MISSING]", fg="red")

        self.start_time = time.time()
        self.is_accepting_input = True
        # Start the 1250ms countdown
        self.timeout_id = self.root.after(self.TIME_LIMIT, self.handle_timeout)

    def end_experiment(self):
        self.root.unbind("<Key>")
        for widget in self.root.winfo_children(): widget.destroy()
        self.show_results_page()

    def show_results_page(self):
        res_frame = tk.Frame(self.root, bg="black")
        res_frame.pack(expand=True, fill="both")

        tk.Label(res_frame, text="Task Results", fg=self.ACC_BLUE, bg="black", font=("Arial", 28, "bold")).pack(pady=20)

        if not self.results:
            tk.Label(res_frame, text="No trials completed.", fg=self.ACC_WHITE, bg="black", font=("Arial", 16)).pack()
        else:
            for condition in ["Local", "Global", "Distractor"]:
                data = [r for r in self.results if r[0] == condition]
                correct_rts = [r[1] for r in data if r[2] == 1]
                avg_rt = sum(correct_rts) / len(correct_rts) if correct_rts else 0
                acc = (sum(r[2] for r in data) / len(data) * 100) if data else 0

                row = f"{condition:<12} | RT: {avg_rt:>7.2f}ms | Acc: {acc:>5.1f}%"
                tk.Label(res_frame, text=row, fg=self.ACC_ORANGE, bg="black", font=("Courier", 18)).pack(pady=5)

        tk.Button(res_frame, text="EXIT", command=self.root.destroy, width=20).pack(pady=40)


if __name__ == "__main__":
    root = tk.Tk()
    app = EmotionExperiment(root)
    root.mainloop()
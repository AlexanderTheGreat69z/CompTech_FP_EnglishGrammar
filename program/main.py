import tkinter as tk
from grammar_checker import Checker
from tkinter import ttk, scrolledtext, messagebox
import io
import sys
import traceback


class App:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("CFG Sentence Checker")
        self.root.geometry("800x600")
        
        self.checker = Checker()

        self.check_sentence = None
        self.create_widgets()
        
    def run_checker(self):
        sentence = self.input_entry.get().strip()
        if not sentence:
            messagebox.showwarning("Input Error", "Please enter a sentence.")
            return

        old_stdout = sys.stdout
        sys.stdout = buffer = io.StringIO()

        try:
            self.checker.run(sentence)
        except Exception:
            traceback.print_exc()

        sys.stdout = old_stdout
        
        self.output_box.insert(tk.END, "-" * 60 + "\n\n")
        self.output_box.insert(tk.END, buffer.getvalue())
        self.output_box.insert(tk.END, "-" * 60 + "\n")
        self.output_box.see(tk.END)

    def clear_output(self):
        self.output_box.delete("1.0", tk.END)
        self.input_entry.delete(0, tk.END)

    def create_widgets(self):
        title = ttk.Label(
            self.root,
            text="CFG Sentence Checker",
            font=("Arial", 18, "bold")
        )
        title.pack(pady=10)

        input_label = ttk.Label(self.root, text="Enter a sentence:")
        input_label.pack(anchor="w", padx=20)

        self.input_entry = ttk.Entry(self.root, font=("Arial", 12))
        self.input_entry.pack(fill="x", padx=20, pady=5)

        check_btn = ttk.Button(
            self.root,
            text="Check Sentence",
            command=self.run_checker
        )
        check_btn.pack(pady=10)

        output_label = ttk.Label(self.root, text="Output:")
        output_label.pack(anchor="w", padx=20)

        self.output_box = scrolledtext.ScrolledText(
            self.root,
            height=20,
            font=("Consolas", 11)
        )
        self.output_box.pack(fill="both", expand=True, padx=20, pady=5)

        clear_btn = ttk.Button(
            self.root,
            text="Clear",
            command=self.clear_output
        )
        clear_btn.pack(pady=5)

    def show_startup_error(self):
        self.output_box.insert(
            tk.END,
            "❌ Compiler failed to load.\n\n"
            "Reason:\n"
            f"{self.compiler_error}\n\n"
            "Fix:\n"
            "1. Install SpaCy:\n"
            "   python -m pip install spacy\n\n"
            "2. Install language model:\n"
            "   python -m spacy download en_core_web_sm\n\n"
            "Restart the application after installing.\n"
        )
        self.output_box.see(tk.END)

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    App().run()

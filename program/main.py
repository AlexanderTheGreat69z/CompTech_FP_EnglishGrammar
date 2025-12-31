import tkinter as tk
from tkinter import ttk
from tkinter import scrolledtext, filedialog, messagebox

class App:
    def __init__(self):
        self.__root = tk.Tk()
        self.__root_init("My App", (800,600))
        
    def __root_init(self, title:str, size:tuple[int,int]):
        w, h = size
        self.__root.title(title)
        self.__root.geometry(f"{w}x{h}")
        
    def run(self):
        self.__root.mainloop()
        
App().run()
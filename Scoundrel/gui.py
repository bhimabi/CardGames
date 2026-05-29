import tkinter as tk
from tkinter import ttk

def add2list(event=None):
    text = entry.get()
    if text:
        text_list.insert(tk.END, text)
        entry.delete(0, tk.END)


root = tk.Tk()
root.title('Scoundrel')

root.rowconfigure(0, weight=1)
root.columnconfigure(0, weight=1)

frame = ttk.Frame(root)
frame.grid(row=0, column=0, sticky='nsew', padx=50, pady=100)

frame.rowconfigure(1, weight=1)
frame.columnconfigure(0, weight=1)
# frame.columnconfigure(0, weight=1)

entry = ttk.Entry(frame)
entry.grid(row=0, column=0, sticky='ew')
entry.bind("<Return>", add2list)


entry_btn = ttk.Button(frame, text='Add', command=add2list)
entry_btn.grid(row=0, column=1)

text_list = tk.Listbox(frame)
text_list.grid(row=1, column=0, columnspan=2, sticky="nsew")

root.mainloop()

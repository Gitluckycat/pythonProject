import tkinter as tk
from PIL import Image, ImageTk
from tkinter import Frame, Button, simpledialog, messagebox, Canvas
import 景区初始化 as Init


class MapApp():
    def __init__(self, master):
        self.master = master
        self.master.config()
        self.attractions = []
        self.add_attraction_button = Button(self.master, text='添加景点', command=self.add_attraction)
        self.add_attraction_button.pack()
        self.Pilimage = Image.open(r"C:\Users\lenovo\Desktop\景区图片1.jpg").resize((1000, 600))
        self.image = ImageTk.PhotoImage(image=self.Pilimage)
        self.canvas = Canvas(self.master, width=1000, height=600, background="palegoldenrod")
        self.canvas.create_image(500, 300, image=self.image, anchor=tk.CENTER)
        self.canvas.pack()

    def add_attraction(self):
        id = simpledialog.askstring('Input', '输入景点的ID：')
        name = simpledialog.askstring('Input', '输入景点的名字：')
        position = simpledialog.askstring('Input', '输入景点的位置：')
        x, y = map(int, position.split(','))
        self.attractions.append(Init.Spot(id, name, x, y))
        self.canvas.create_oval(x-5, y-5, x+5, y+5, fill='blue')


def main():
    root = tk.Tk()
    plate = MapApp(root)
    root.mainloop()


if __name__ == '__main__':
    main()
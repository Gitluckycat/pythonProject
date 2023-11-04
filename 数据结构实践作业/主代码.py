import tkinter as tk
from PIL import Image, ImageTk
from tkinter import Frame, Button, simpledialog, messagebox, Canvas
import 景区初始化 as Init

picture_1 = r"C:\Users\lenovo\Desktop\景区图片1.jpg"


class MapApp():
    def __init__(self, master):
        self.master = master
        self.master.config()
        self.attractions = []
        self.add_attraction_button = Button(self.master, text='添加景点', command=self.add_attraction)
        self.add_attraction_button.pack()

    def info_window(self):
        tk.Button(self.master, text='添加节点信息', bg='#00BFFF', font=('bold', 12), width=12, height=1,
                  command=self.add_attraction).place(x=600, y=180)
        tk.Button(self.master, text='显示景区地图', bg='#7FFFD4', font=('bold', 12), width=12, height=1,
                  command=self.add_attraction).place(x=600, y=360)
        tk.Button(self.master, text='输入导航方向', bg='Gold', font=('bold', 12), width=12, height=1,
                  command=self.draw_view).place(x=120, y=240)

    def add_attraction(self):
        id = simpledialog.askstring('Input', '输入景点的ID：')
        name = simpledialog.askstring('Input', '输入景点的名字：')
        position = simpledialog.askstring('Input', '输入景点的位置：')

        if id and name and position:
            x, y = map(int, position.split(','))
            self.attractions.append(Init.Spot(id, name, x, y))

        else:
            messagebox.showerror(title="错误", message="请正确输入")

    def draw_view(self):
        location_view = tk.Toplevel(self.master)
        cv = Canvas(location_view, width=800, height=600)
        cv.pack(fill='both', expand=True)
        o1 = cv.create_oval(5, 10, 20, 25, outline='yellow', fill='yellow', width=2)
        o2 = cv.create_oval(50, 80, 70, 100, outline='yellow', fill='yellow', width=2)
        cv.create_line(20, 25, 50, 80)
        cv.create_text(10, 17, text='1')


def get_image(picturename, width, height):
    im = Image.open(picturename).resize((width, height))
    return ImageTk.PhotoImage(im)


def main():
    root = tk.Tk()
    root.geometry('800x600')
    root.title("初始界面")
    canvas_root = tk.Canvas(root, width=800, height=600)
    im_root = get_image(picture_1, 800, 600)
    canvas_root.create_image(400, 300, image=im_root)
    canvas_root.pack()
    plate = MapApp(root)
    plate.info_window()
    root.mainloop()


if __name__ == '__main__':
    main()
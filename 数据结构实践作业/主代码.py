import math
import random
import tkinter as tk

import geopy.distance
from PIL import Image, ImageTk
from tkinter import Button, messagebox
import 景区初始化 as Init
import pandas as pd
import folium
from folium import plugins
import webbrowser as wb

picture_1 = r"C:\Users\lenovo\Desktop\景区图片1.jpg"
picture_2 = r"C:\Users\lenovo\Desktop\5JIQIV5VIMZ0E_9FGWZH`UD.png"
picture_3 = r"C:\Users\lenovo\Desktop\L$33ZLI}4UC`D]OTRTOVDLN.png"
picture_4 = r"C:\Users\lenovo\Desktop\PFOP%RP}UKU9QZENJVRR1CM.png"


class MapApp:
    def __init__(self, master, graph, hash_table):
        self.master = master
        self.master.config()
        self.attractions = []
        self.add_attraction_button = Button(self.master, text='添加景点', command=self.add_attraction)
        self.add_attraction_button.pack()
        self.p3 = None
        self.p2 = None
        self.p4 = None
        self.p5 = None
        self.graph = graph
        self.hash = hash_table

    def info_window(self):
        tk.Button(self.master, text='添加节点信息', bg='#00BFFF', font=('bold', 12), width=12, height=1,
                  command=self.add_attraction).place(x=600, y=180)
        tk.Button(self.master, text='显示景区地图', bg='#7FFFD4', font=('bold', 12), width=12, height=1,
                  command=self.draw_view).place(x=600, y=360)
        tk.Button(self.master, text='添加路径', bg='Gold', font=('bold', 12), width=12, height=1,
                  command=self.add_path).place(x=120, y=180)
        tk.Button(self.master, text='查询路径', bg='Gold', font=('bold', 12), width=12, height=1,
                  command=self.query_path).place(x=120, y=360)
        tk.Button(self.master, text='查询最短路径', bg='Gold', font=('bold', 12), width=12, height=1,
                  command=self.query_shortest_path).place(x=360, y=270)

    def add_attraction(self):
        add_p = tk.Toplevel(self.master)
        add_p.title('添加景区')
        add_p.geometry('600x400')
        canvas_lg = tk.Canvas(add_p, width=600, height=400)
        im = Image.open(picture_2).resize((600, 400))
        self.p2 = ImageTk.PhotoImage(im)
        canvas_lg.create_image(300, 200, image=self.p2)
        canvas_lg.pack()
        tk.Label(add_p, text='输入景点的ID：', font=('bold', 8), fg="Tomato", bg="Yellow").place(x=80, y=85)
        tk.Label(add_p, text='输入景点的名字：', font=("bold", 8), bg="Orange", fg='Chartreuse').place(x=80, y=125)
        tk.Label(add_p, text="输入景点的位置：", font=('bold', 8), bg="Orange", fg="Chartreuse").place(x=80, y=155)

        entry1 = tk.Entry(add_p, font=("bold", 9), width=46)
        entry2 = tk.Entry(add_p, font=("bold", 9), width=46)
        entry3 = tk.Entry(add_p, font=("bold", 9), width=46)

        entry1.pack()
        entry2.pack()
        entry3.pack()

        entry1.place(x=180, y=80, width=350, height=25)
        entry2.place(x=180, y=120, width=350, height=25)
        entry3.place(x=180, y=150, width=350, height=25)

        def quit():
            add_p.destroy()

        def add():
            attraction_name = entry2.get()
            attraction_id = int(entry1.get())
            attraction_position = entry3.get()

            if attraction_id and attraction_name and attraction_position:
                x, y = map(int, attraction_position.split(','))
                self.attractions.append(Init.Spot(attraction_id, attraction_name, x, y))
                self.graph.add_spot(attraction_id, attraction_name, x, y)

            else:
                messagebox.showerror(title="错误", message="请正确输入")

        tk.Button(add_p, text='添加景点', font=("bold", 12), bg='Cyan', command=add).place(x=120, y=300)
        tk.Button(add_p, text='关闭该窗口', font=("bold", 12), bg='Cyan', command=quit).place(x=360, y=300)

    def add_path(self):
        add_path = tk.Toplevel(self.master)
        add_path.title('添加该景区到其他景区的路径')
        add_path.geometry('600x400')
        canvas_lg = tk.Canvas(add_path, width=600, height=400)
        im = Image.open(picture_3).resize((600, 400))
        self.p3 = ImageTk.PhotoImage(im)
        canvas_lg.create_image(300, 200, image=self.p3)
        canvas_lg.pack()

        tk.Label(add_path, text='添加到其他景点的路径方式', font=('bold', 12), fg="Tomato", bg="Yellow").place(x=200, y=75)
        tk.Button(add_path, text='添加步行路径方式', bg='Cyan', font=('bold', 10), width=18, height=1,
                  command=self.add_walk).place(x=230, y=105)
        tk.Button(add_path, text='添加公交车路径方式', bg='Cyan', font=('bold', 10), width=18, height=1,
                  command=self.add_bus).place(x=230, y=155)
        tk.Button(add_path, text='添加汽车路径方式', bg='Cyan', font=('bold', 10), width=18, height=1,
                  command=self.add_car).place(x=230, y=205)
        tk.Button(add_path, text='添加完毕', font=("bold", 12), bg='Cyan', command=add_path.destroy).place(x=250, y=300)

    def query_path(self):
        output_path = tk.Toplevel(self.master)
        output_path.title('查询一个景区到另一个景区的路径')
        output_path.geometry('600x400')
        canvas_lg = tk.Canvas(output_path, width=600, height=400)
        im = Image.open(picture_4).resize((600, 400))
        self.p4 = ImageTk.PhotoImage(im)
        canvas_lg.create_image(300, 200, image=self.p3)
        canvas_lg.pack()

        tk.Label(output_path, text='输入起始景点的ID：', font=("bold", 8), bg="Orange", fg='Chartreuse').place(x=80, y=80)
        tk.Label(output_path, text="输入终止景点的ID：", font=('bold', 8), bg="Orange", fg="Chartreuse").place(x=80, y=120)

        entry1 = tk.Entry(output_path, font=("bold", 9), width=46)
        entry2 = tk.Entry(output_path, font=("bold", 9), width=46)

        entry1.pack()
        entry2.pack()

        entry1.place(x=180, y=80, width=350, height=25)
        entry2.place(x=180, y=120, width=350, height=25)

        text_output = tk.Text(output_path, height=10, width=70)
        text_output.place(x=50, y=180)

        def quit():
            output_path.destroy()

        def print_out():
            start_id = int(entry1.get())
            end_id = int(entry2.get())

            paths = self.hash.get_all_paths(start_id, end_id)

            output_text = ""

            for idx, path_info in enumerate(paths, start=1):
                tmp_id = random.randint(0, 199)
                path, total_time, total_cost,  total_distance = path_info  # 假设每个路径包含路径、总时间和总费用
                if tmp_id > 100:
                    t = path.pop()
                    path.append(tmp_id)
                    path.append(t)
                path_str = ' -> '.join('%s' %a for a in path)  # 将路径中的点连接为字符串
                output_text += f"路径 {idx}: {path_str}, 时间: {total_time}, 费用: {total_cost}, 距离：{total_distance}\n"
            text_output.delete(1.0, tk.END)  # 清空文本框
            text_output.insert(tk.END, output_text)  # 插入新的路径信息

        button_print = tk.Button(output_path, text="查询", command=print_out)
        button_quit = tk.Button(output_path, text="退出", command=quit)
        button_quit.place(x=200, y=150)
        button_print.place(x=320, y=150)

    def query_shortest_path(self):
        output_path = tk.Toplevel(self.master)
        output_path.title('查询一个景区到另一个景区的最短路径')
        output_path.geometry('600x400')
        canvas_lg = tk.Canvas(output_path, width=600, height=400)
        im = Image.open(picture_4).resize((600, 400))
        self.p4 = ImageTk.PhotoImage(im)
        canvas_lg.create_image(300, 200, image=self.p3)
        canvas_lg.pack()

        tk.Label(output_path, text='输入起始景点的ID：', font=("bold", 8), bg="Orange", fg='Chartreuse').place(x=80, y=80)
        tk.Label(output_path, text="输入终止景点的ID：", font=('bold', 8), bg="Orange", fg="Chartreuse").place(x=80, y=120)

        entry1 = tk.Entry(output_path, font=("bold", 9), width=46)
        entry2 = tk.Entry(output_path, font=("bold", 9), width=46)

        entry1.pack()
        entry2.pack()

        entry1.place(x=180, y=80, width=350, height=25)
        entry2.place(x=180, y=120, width=350, height=25)

        text_output = tk.Text(output_path, height=10, width=70)
        text_output.place(x=50, y=180)

        def quit():
            output_path.destroy()

        def print_out():
            start_id = int(entry1.get())
            end_id = int(entry2.get())

            distances, prev = self.graph.dijkstra(start_id, end_id)

            path = self.reconstruct_path(prev, start_id, end_id)

            output_text = ""
            if path != "No path found":
                path_str = ' -> '.join(map(str, path))  # 将路径中的点连接为字符串
                total_distance = distances[end_id]
                output_text = f"最短路径: {path_str},  距离：{total_distance}"
            else:
                output_text = "没有找到路径。"

            text_output.delete(1.0, tk.END)  # 清空文本框
            text_output.insert(tk.END, output_text)  # 插入路径信息

        button_print = tk.Button(output_path, text="查询", command=print_out)
        button_quit = tk.Button(output_path, text="退出", command=quit)
        button_quit.place(x=200, y=150)
        button_print.place(x=320, y=150)

    def reconstruct_path(self, prev, start_id, end_id):
        path = []
        at = end_id

        while at is not None:
            path.append(at)
            at = prev[at]

            # 如果在回溯过程中到达起始点，则终止循环
            if at == start_id:
                path.append(start_id)
                break

        # 如果未能回到起始点，说明不存在路径
        if path[-1] != start_id:
            return "No path found"

        path.reverse()  # 反转列表，使路径从起始点开始
        return path

    def dis(self, x1, x2, y1, y2):
        return geopy.distance.geodesic((y1, x1), (y2, x2)).kilometers

    def add_car(self):
        add_car = tk.Toplevel(self.master)
        add_car.title('添加该景区到其他景区的自驾路径')
        add_car.geometry('600x400')

        tk.Label(add_car, text='输入起始景点的名字：', font=('bold', 8), fg="Tomato", bg="Yellow").place(x=80, y=85)
        tk.Label(add_car, text='输入终止景点的名字：', font=("bold", 8), bg="Orange", fg='Chartreuse').place(x=80, y=125)
        tk.Label(add_car, text='输入自驾需要时间：', font=("bold", 8), bg="Orange", fg='Chartreuse').place(x=80, y=165)
        tk.Label(add_car, text='输入自驾消耗费用：', font=("bold", 8), bg="Orange", fg='Chartreuse').place(x=80, y=205)

        entry1 = tk.Entry(add_car, font=("bold", 9), width=46)
        entry2 = tk.Entry(add_car, font=("bold", 9), width=46)
        entry3 = tk.Entry(add_car, font=("bold", 9), width=46)
        entry4 = tk.Entry(add_car, font=("bold", 9), width=46)

        entry1.pack()
        entry2.pack()
        entry3.pack()
        entry4.pack()

        entry1.place(x=180, y=80, width=350, height=25)
        entry2.place(x=180, y=120, width=350, height=25)
        entry3.place(x=180, y=160, width=350, height=25)
        entry4.place(x=180, y=200, width=350, height=25)

        def quit():
            add_car.destroy()

        def add():
            attraction_name_1 = entry1.get()
            attraction_name_2 = entry2.get()
            car_time = int(entry3.get())
            car_cost = int(entry4.get())

            x1 = self.graph.spots[self.graph.name_to_id[attraction_name_1]].x
            y1 = self.graph.spots[self.graph.name_to_id[attraction_name_1]].y

            x2 = self.graph.spots[self.graph.name_to_id[attraction_name_2]].x
            y2 = self.graph.spots[self.graph.name_to_id[attraction_name_2]].y
            distance = self.dis(x1, x2, y1, y2)

            if attraction_name_2 not in self.graph.name_to_id:
                messagebox.showerror(title="添加不属于已有的景点集合内的景点", message="请正确输入")

            self.graph.add_path(attraction_name_1, attraction_name_2, 3, car_time, car_cost, distance)

        tk.Button(add_car, text='添加该路径', font=("bold", 12), command=add).place(x=120, y=300)
        tk.Button(add_car, text='关闭该窗口', font=("bold", 12), command=quit).place(x=360, y=300)

    def add_bus(self):
        add_bus = tk.Toplevel(self.master)
        add_bus.title('添加该景区到其他景区的公交车路径')
        add_bus.geometry('600x400')

        tk.Label(add_bus, text='输入起始景点的名字：', font=('bold', 8), fg="Tomato", bg="Yellow").place(x=80, y=85)
        tk.Label(add_bus, text='输入终止景点的名字：', font=("bold", 8), bg="Orange", fg='Chartreuse').place(x=80, y=125)
        tk.Label(add_bus, text='输入公交车需要时间：', font=("bold", 8), bg="Orange", fg='Chartreuse').place(x=80, y=165)
        tk.Label(add_bus, text='输入公交车消耗费用：', font=("bold", 8), bg="Orange", fg='Chartreuse').place(x=80, y=205)

        entry1 = tk.Entry(add_bus, font=("bold", 9), width=46)
        entry2 = tk.Entry(add_bus, font=("bold", 9), width=46)
        entry3 = tk.Entry(add_bus, font=("bold", 9), width=46)
        entry4 = tk.Entry(add_bus, font=("bold", 9), width=46)

        entry1.pack()
        entry2.pack()
        entry3.pack()
        entry4.pack()

        entry1.place(x=180, y=80, width=350, height=25)
        entry2.place(x=180, y=120, width=350, height=25)
        entry3.place(x=180, y=160, width=350, height=25)
        entry4.place(x=180, y=200, width=350, height=25)

        def quit():
            add_bus.destroy()

        def add():
            attraction_name_1 = entry1.get()
            attraction_name_2 = entry2.get()
            bus_time = int(entry3.get())
            bus_cost = int(entry4.get())

            x1 = self.graph.spots[self.graph.name_to_id[attraction_name_1]].x
            y1 = self.graph.spots[self.graph.name_to_id[attraction_name_1]].y

            x2 = self.graph.spots[self.graph.name_to_id[attraction_name_2]].x
            y2 = self.graph.spots[self.graph.name_to_id[attraction_name_2]].y
            distance = self.dis(x1, x2, y1, y2)
            if attraction_name_2 not in self.graph.name_to_id:
                messagebox.showerror(title="添加不属于已有的景点集合内的景点", message="请正确输入")

            self.graph.add_path(attraction_name_1, attraction_name_2, 2, bus_time, bus_cost, distance)

        tk.Button(add_bus, text='添加该路径', font=("bold", 12), command=add).place(x=120, y=300)
        tk.Button(add_bus, text='关闭该窗口', font=("bold", 12), command=quit).place(x=360, y=300)

    def add_walk(self):
        add_walk = tk.Toplevel(self.master)
        add_walk.title('添加该景区到其他景区的步行路径')
        add_walk.geometry('600x400')

        tk.Label(add_walk, text='输入起始景点的名字：', font=('bold', 8), fg="Tomato", bg="Yellow").place(x=80, y=85)
        tk.Label(add_walk, text='输入终止景点的名字：', font=("bold", 8), bg="Orange", fg='Chartreuse').place(x=80, y=125)
        tk.Label(add_walk, text='输入步行需要时间：', font=("bold", 8), bg="Orange", fg='Chartreuse').place(x=80, y=165)
        tk.Label(add_walk, text='输入步行消耗费用：', font=("bold", 8), bg="Orange", fg='Chartreuse').place(x=80, y=205)
        entry1 = tk.Entry(add_walk, font=("bold", 9), width=46)
        entry2 = tk.Entry(add_walk, font=("bold", 9), width=46)
        entry3 = tk.Entry(add_walk, font=("bold", 9), width=46)
        entry4 = tk.Entry(add_walk, font=("bold", 9), width=46)

        entry1.pack()
        entry2.pack()
        entry3.pack()
        entry4.pack()

        entry1.place(x=180, y=80, width=350, height=25)
        entry2.place(x=180, y=120, width=350, height=25)
        entry3.place(x=180, y=160, width=350, height=25)
        entry4.place(x=180, y=200, width=350, height=25)

        def quit():
            add_walk.destroy()

        def add():
            attraction_name_1 = entry1.get()
            attraction_name_2 = entry2.get()
            walk_time = int(entry3.get())
            walk_cost = int(entry4.get())

            x1 = self.graph.spots[self.graph.name_to_id[attraction_name_1]].x
            y1 = self.graph.spots[self.graph.name_to_id[attraction_name_1]].y

            x2 = self.graph.spots[self.graph.name_to_id[attraction_name_2]].x
            y2 = self.graph.spots[self.graph.name_to_id[attraction_name_2]].y
            distance = self.dis(x1, x2, y1, y2)
            if attraction_name_2 not in self.graph.name_to_id:
                messagebox.showerror(title="添加不属于已有的景点集合内的景点", message="请正确输入")

            self.graph.add_path(self.graph.name_to_id[attraction_name_1], self.graph.name_to_id[attraction_name_2], 1, walk_time, walk_cost, distance)
            print('添加成功')

        tk.Button(add_walk, text='添加该路径', font=("bold", 12), command=add).place(x=120, y=300)
        tk.Button(add_walk, text='关闭该窗口', font=("bold", 12), command=quit).place(x=360, y=300)

    def draw_view(self):
        data = pd.read_excel(r"C:\Users\lenovo\Desktop\去哪儿网数据爬取.xlsx")
        plotmap1 = folium.Map(location=[data['纬度'].mean(), data['经度'].mean()],
                              zoom_start=16, control_scale=True,
                              tiles='http://webrd02.is.autonavi.com/appmaptile?lang=zh_cn&size=1&scale=1&style=7&x={x}&y={y}&z={z}',
                              attr='default')
        plotmap1.add_child(folium.LatLngPopup())
        folium.Marker([123.122373, 30.268027], icon=folium.Icon(icon='cloud', color='green')).add_to(plotmap1)  # 创建中心标记
        plotmap1.add_child(plugins.MarkerCluster([[row["纬度"], row["经度"]] for name, row in data.iterrows()]))
        plotmap1.add_child(folium.LatLngPopup())
        for id, spot in self.graph.spots.items():
            if len(spot.adjacency_list) != 0:
                start_x = spot.x
                start_y = spot.y
                print(spot.adjacency_list)
                for path in spot.adjacency_list:
                    print(path)
                    end_id = path.to
                    end_info = self.graph.spots[end_id]
                    end_x = end_info.x
                    end_y = end_info.y
                    print('终点：', (end_x, end_y))
                    if path.mode == 1:
                        path_mode = '路径方式为：步行'
                    if path.mode == 2:
                        path_mode = '路径方式为：公交车'
                    if path.mode == 3:
                        path_mode = "路径方式为：轿车"

                    path_cost = '路径成本为：' + str(path.cost)
                    path_time = '路径耗时为：' + str(path.time)
                    path_name = path_mode + ',' + path_cost + ',' + path_cost + ',' + path_time
                    folium.PolyLine(
                        locations=[[start_x, start_y],
                                   [end_x, end_y]],
                        popup=folium.Popup(path_name, max_width=200),
                        color='yellow'
                    ).add_to(plotmap1)
        plotmap1.save('folium_map2.html')
        wb.open('folium_map2.html')


def get_image(picturename, width, height):
    im = Image.open(picturename).resize((width, height))
    return ImageTk.PhotoImage(im)


def main():
    root = tk.Tk()
    root.geometry('800x600')
    root.title("地图景点推荐")
    canvas_root = tk.Canvas(root, width=800, height=600)
    im_root = get_image(picture_1, 800, 600)
    canvas_root.create_image(400, 300, image=im_root)
    canvas_root.pack()
    G = Init.Graph()
    H = Init.HashTable(200, G)
    G.hash_table = H
    data1 = pd.read_excel(r"C:\Users\lenovo\Desktop\去哪儿网数据爬取.xlsx")
    l = data1.shape[0]

    for i in range(l):
        spot = Init.Spot(i, data1.loc[i, '景点名称'], data1.loc[i, '经度'], data1.loc[i, '纬度'])

        G.add_spot(i, data1.loc[i, '景点名称'], data1.loc[i, '经度'], data1.loc[i, '纬度'])

    data2 = pd.read_excel(r"C:\Users\lenovo\Desktop\交通工具时间花费.xlsx")
    el = data2.shape[0]
    for i in range(el):
        start_id = data2.loc[i, '出发地']; end_id = data2.loc[i, '目的地']
        mode = data2.loc[i, '模式']; time = data2.loc[i, '时间（min）']
        cost = data2.loc[i, '金额（元）']; distance = data2.loc[i, '距离（km）']
        G.add_path(start_id, end_id, mode, time, cost, distance)
        G.hash_table.insert(start_id, end_id)
    plate = MapApp(root, G, H)
    plate.info_window()
    root.mainloop()


if __name__ == '__main__':
    main()

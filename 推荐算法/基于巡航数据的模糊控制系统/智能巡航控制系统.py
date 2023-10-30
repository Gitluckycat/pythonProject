# 模糊逻辑是一种方法论，其前提是事物的‘真实性’可以在连续统上表达。这就是说有些东西不是真的或假的，而是部分真的或假的
# 模糊变量具有一个清晰的值，该值在预定义的域上具有一些数字。
# 模糊变量也有几个术语用于描述变量。这些术语合在一起就是模糊集，可用于描述模糊变量的模糊值。这些术语一般是“差”“一般”和“好”等形容词。
# 每个术语有一个隶属度函数，用于定义一个清晰的值如何从0到1的比例映射到该术语。本质上，描述了某个事物的‘好‘程度
#
# 模糊控制系统使用一组规则连接模糊变量，规则用于描述一个或多个模糊变量与另一个模糊变量之间关系的映射。这些规则用IF-THEN语句表示：
# IF部分称为先行词，THEN部分称为结果词
import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl


# 智能控制巡航系统用于保持与模拟人类行为的前车之间的速度和距离
# 定义模糊变量。创建新的先行/后继对象，保存全局变量和成员函数

temperature = ctrl.Antecedent(np.arange(0, 111, 1), 'temperature')
cloud = ctrl.Antecedent(np.arange(0, 101, 1), 'cloud')
speed = ctrl.Consequent(np.arange(0, 101, 1), 'speed')

print('Temperature:', temperature.universe)
print('Cloud:', cloud.universe)
print('Speed:', speed.universe)

temperature['Freezing'] = fuzz.trapmf(temperature.universe, [0, 0, 30, 50])
temperature['Cool'] = fuzz.trimf(temperature.universe, [30, 50, 70])
temperature['Warm'] = fuzz.trimf(temperature.universe, [50, 70, 90])
temperature['Hot'] = fuzz.trapmf(temperature.universe, [70, 90, 110, 110])
temperature.view()

cloud['Sunny'] = fuzz.trapmf(cloud.universe, [0, 0, 20, 40])
cloud['Cloudy'] = fuzz.trimf(cloud.universe, [20, 50, 80])
cloud['Overcast'] = fuzz.trapmf(cloud.universe, [60, 80, 100, 100])
cloud.view()

speed['Slow'] = fuzz.trapmf(speed.universe, [0, 0, 25, 75])
speed['Fast'] = fuzz.trapmf(speed.universe, [25, 75, 100, 100])
speed.view()

# 为了使这些成员函数发挥作用，需要定义输入和输出变量之间的模糊关系。
# 本文考虑简单规则：如果温度温暖，云层晴朗，速度会很快；如果温度低，云层多云，则速度将很慢。
rule1 = ctrl.Rule(temperature['Warm'] & cloud['Sunny'], speed['Fast'])
rule2 = ctrl.Rule(temperature['Cool'] & cloud['Cloudy'], speed['Slow'])
# 由于已经定义了规则，因此可以创建一个系统
Cruise_ctrl = ctrl.ControlSystem([rule1, rule2])

Cruise_ctrl.input['temperature'] = 64
Cruise_ctrl.input['cloud'] = 22
Cruise_ctrl.compute()
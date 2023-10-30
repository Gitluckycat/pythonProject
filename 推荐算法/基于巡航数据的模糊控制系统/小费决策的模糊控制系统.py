import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl


quality = ctrl.Antecedent(np.arange(0, 11, 1), 'quality')
service = ctrl.Antecedent(np.arange(0, 11, 1), 'service')
tip = ctrl.Consequent(np.arange(0, 26, 1), 'tip')
print('Quality:', quality.universe)
print('Service:', service.universe)
print('Tip:', tip.universe)


quality.automf(3)
print(quality.terms)
quality.view()
# 设置了三个模糊成员函数

service.automf(3)
print(service.terms)
service.view()

tip['low'] = fuzz.trimf(tip.universe, [0, 0, 13])
tip['medium'] = fuzz.trimf((tip.universe, [0, 13, 25]))
tip['high'] = fuzz.trimf(tip.universe, [13, 25, 25])
print(tip.terms)
tip.view()

rule1 = ctrl.Rule(quality['poor'] | service['poor'], tip['low'])
rule2 = ctrl.Rule(service['average'], tip['medium'])
rule3 = ctrl.Rule(service['good'] | quality['good'], tip['high'])

# 控制系统
tipping_ctrl = ctrl.ControlSystem([rule1, rule2, rule3])
tipping = ctrl.ControlSystemSimulation(tipping_ctrl)

# 输入仿真数据，将service设定为9.8， quality设定为6.5分
tipping.input['service'] = 9.8
tipping.input['quality'] = 6.5

tipping.compute()

print('Recommended Tip:', round(tipping.output['tip'], 1))
tip.view(sim=tipping)
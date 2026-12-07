import re
p = r'guid:/s*'
print('pattern repr:', repr(p))
t = open('Assets/AdSDK/Font/DroidSansFallback SDF.asset.meta','r',encoding='utf-8').read()
print('space match:', re.search('guid: ', t))
print('dotstar:', re.search('guid:.{0,3}', t))
try:
    print('compiled:', re.compile(p).search(t))
except Exception as e:
    print('compile err', e)

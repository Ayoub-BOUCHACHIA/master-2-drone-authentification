import json
import gmplot
from numpy.core.fromnumeric import trace


def draw_path(path,name):
  traces = path
  latitude_list = []
  longitude_list = []

  for trace in traces:
      longitude_list.append(float(trace[4]))
      latitude_list.append(float(trace[5]))

  print("latitude : ",latitude_list)
  print("longitude : ",longitude_list)

  
  gmap3 = gmplot.GoogleMapPlotter(latitude_list[0],longitude_list[0], 16)
  
  # scatter method of map object 
  # scatter points on the google map
  
  gmap3.scatter(latitude_list, longitude_list, '#6e2142', size = 7, marker = False )
  
  # Plot method Draw a line in
  # between given coordinates
  
  gmap3.plot(latitude_list, longitude_list, 'cornflowerblue', edge_width = 2.5)
  gmap3.draw("./path/map"+str(name)+".html" )


#load mission
with open("C:\\Users\\al bassair\\Dropbox\\Mon PC (DESKTOP-T4COBAF)\\Desktop\\data\\legitimate\\region_1\\data_trace_51.csv","r") as mission:
    data = mission.readlines()[3:]


with open('models\parameters\parameters.json') as data_file:
    parameters = json.load(data_file)
        
i = 0
def translate(trace,l_lon,l_lat):
    trace[4]= trace[4]-l_lon 
    trace[5]= trace[5]-l_lat
    return trace


def translate_path(path):
    new_path = []
    old_path = []
    x = [float(x) for x in path[0].split(",")]
    l_lon=x[4]-parameters['translat']['lon']
    l_lat=x[5]-parameters['translat']['lat']

    for trace in path:
        old_trace = [float(x) for x in trace.split(",")]
        old_path.append(old_trace)
        new_trace = translate(old_trace.copy(),l_lon,l_lat)
        new_path.append(new_trace)
    
    return (old_path,new_path)


(old_path,new_path) = translate_path(data)

print(old_path)
print(new_path)
draw_path(old_path,'_old_path')
draw_path(new_path,'_new_path')



# import os

# os.environ["CUDA_DEVICE_ORDER"]="PCI_BUS_ID"
# os.environ["CUDA_VISIBLE_DEVICES"]="0" 


from numpy.core.fromnumeric import trace
import tensorflow as tf
import os
import numpy as np
import json
import tensorflow as tf
from tensorflow.keras.layers import Masking
from tensorflow.keras.models import Sequential

print("version: ", tf.__version__)

class Authenticat_AdaptaMat():
    def __init__(self,adaptaMat):
        self.data_rows = 24
        self.data_columns = 6
        self.channels = 1
        self.data_shape = (self.data_rows, self.data_columns, self.channels)
        with open('models\parameters\parameters.json') as data_file:
            self.parameters = json.load(data_file)
            
        self.adaptative_matrice = []
        i=0
        for x in adaptaMat.split(";"):
            trace = []
            for y in x.split(','):
                trace.append(float(y))        
            
            if i==0:        
                i=-1
                self.l_lon = trace[4]-self.parameters['translat']['lon']
                self.l_lat = trace[5]-self.parameters['translat']['lat']
                
            self.adaptative_matrice.append(self.normlize(self.translate(trace)))

        self.adaptative_matrice = np.array(self.adaptative_matrice, dtype="float32").reshape(self.data_shape)
        
        #self.adaptative_matrice = np.full(self.data_shape, -10, dtype="float32")

        self.BASDIR = "models\dense_gan_model\discriminator.h5"
        self.discriminator =  tf.keras.models.load_model(self.BASDIR)
        self.classifier = Sequential()
        self.classifier.add(Masking(mask_value=-10,input_shape=self.data_shape))
        self.classifier.add(self.discriminator)
        self.discriminator = self.classifier
        
    


    def authenticate(self,new_trace=None):
        if new_trace:
            self.adaptative_matrice = self.adaptative_matrice[1:]
            new_trace = np.array(self.normlize(self.translate([float(x) for x in new_trace.split(",")])),dtype="float32").reshape((1,6,1))
            print(new_trace)
            self.adaptative_matrice = np.append(self.adaptative_matrice, new_trace ,axis=0)
            result = self.discriminator.predict(np.array([self.adaptative_matrice]))
        else:
            result = self.discriminator.predict(np.array([self.adaptative_matrice]))
            
        return result
    
    def translate(self,trace):
        trace[4]= trace[4]-self.l_lon 
        trace[5]= trace[5]-self.l_lat
        return trace

    def Min_Max_Normalization(self,val,min,max):
        
        return (val-min)/(max-min)


    def normlize(self,trace):

        new_data = []
        
        new_alt = self.Min_Max_Normalization(trace[0],self.parameters['alt']['min'],self.parameters['alt']['max'])
        new_pitch = self.Min_Max_Normalization(trace[1],self.parameters['pitch']['min'],self.parameters['pitch']['max'])
        new_roll = self.Min_Max_Normalization(trace[2],self.parameters['roll']['min'],self.parameters['roll']['max'])
        new_yaw = self.Min_Max_Normalization(trace[3],self.parameters['yaw']['min'],self.parameters['yaw']['max'])
        new_lon = self.Min_Max_Normalization(trace[4],self.parameters['lon']['min'],self.parameters['lon']['max'])      
        new_lat = self.Min_Max_Normalization(trace[5],self.parameters['lat']['min'],self.parameters['lat']['max'])

        new_data.append([new_alt,new_pitch,new_roll,new_yaw,new_lon,new_lat])

    
        return np.array(new_data,dtype=float)
        
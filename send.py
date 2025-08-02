'''
Archivo con funciones importantes
'''

def get_meanValue(img:np.ndarray ) -> list[int]:
    '''
    funcion que obtiene como parametro una imagen
    y se obtiene el valor promedio

    En esta funcion normalmente se obtiene un ROI
    '''
    ROI = cv2.cvtColor(img,cv2.COLOR_BGR2HSV)
    mean = [np.mean(ROI[:,:,0]),np.mean(ROI[:,:,1]),np.mean(ROI[:,:,2])]

    return mean

def process_Color(ROI: np.ndarray, blue:bool, *args):
    '''
    Aqui se procesa el color para obtener la mascara dependiendo de los  rangos de color
    se le pasa como parametro un ROI, se le establece si pide el color 1 o 2 
    y para una facil identificacion de los procesos tambien se envia pparametros de control
    '''
    global blue_min,blue_max,red_min,red_max
    min = blue_min.copy() 
    if (not blue):
        min = red_min.copy()
        
    max = blue_max.copy() 
    if (not blue):
        max =  red_max.copy()
    #Coloca los rangos dependiendo de si se pide rojo o azul   

    mask = cv2.inRange(ROI.copy(),min,max)
    mask = cv2.medianBlur(mask.copy(),5)
    #Se obtiene la mascara y se le hace un Blur para elimnar ruido sal/pimienta
    #cv2.imshow(("blue" if blue else "red") + args[0], mask.copy())
    cont = sorted( 
        cv2.findContours(mask.copy(),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)[0],
        key=cv2.contourArea,
        reverse=True)[:]
    if not cont:
        return -1
    #Obtiene el contorno de de la mascara mas grande en area
    x,y,w,h = cv2.boundingRect(cont[0])
    #Convierte ese contorno en un rectangulo devolviendo las coordenadas de la diagonal
    if(abs((x-w) * (y-h) / 2 ) > 100):
        pend = calc_Pend(y,h,x,w)
    else:
        return -1
    
    #Calcula y retorna la pendiente
    return pend


while(key != ord("q")):
        '''
        Bucle principal del programa, hace lectura de la camara
        y el procesamiento, para reproducir el sonido dependiendo 
        del procesamiento del color 
        '''
        ret, frame = camera.read()
        frame = cv2.flip(frame,1)
        frameshow = frame.copy()
        frame = cv2.cvtColor(frame.copy(),cv2.COLOR_BGR2HSV)

        playinstrument(plato_l,frame.copy(),frameshow,1,1)
        playinstrument(plato_r,frame.copy(),frameshow,1,3)

        playinstrument(drum_snare,frame.copy(),frameshow,3,2)
        
        playinstrument(drum_hat,frame.copy(),frameshow,2,0)
        playinstrument(bombo,frame.copy(),frameshow,4,3)
        playinstrument(tom_l,frame.copy(),frameshow,2,2)
        playinstrument(tom_b,frame.copy(),frameshow,3,4)
        
        cv2.imshow('Output',frameshow)
        key = cv2.waitKey(1) & 0xFF
    cv2.destroyAllWindows()

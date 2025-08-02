import cv2
import camara
import numpy as np

mean_B: list[int] = []


def get_meanValue(img:np.ndarray ) -> list[int]:

    ROI = cv2.cvtColor(img,cv2.COLOR_BGR2HSV)
    mean = [np.mean(ROI[:,:,0]),np.mean(ROI[:,:,1]),np.mean(ROI[:,:,2])]

    return mean



def get_Color()->list[int]:

    print("Iniciando camara")
    
    camera = cv2.VideoCapture(0)
    key: str = ""

    mean_value = []
    while(key != ord("c")):
        ret, frame = camera.read()
        frame = cv2.flip(frame,1)
        ROI = camara.getROI(frame.copy(),3,3,1,2)
        mean_value = get_meanValue(ROI)
        
        color = cv2.cvtColor(
            np.array([[mean_value]],np.uint8),
            cv2.COLOR_HSV2BGR
            )
        color_Sel = np.full(ROI.shape,color[0,0,:])
        cv2.imshow(
            "Calibrar Color",ROI
             )
        cv2.imshow(
            "Color seleccionado",color_Sel
             )
        
        key = cv2.waitKey(1) & 0xFF
    cv2.destroyAllWindows()

    return mean_value





def main():

    mean_B = get_Color()
    mean_R = get_Color() 

    return mean_B,mean_R

    
    


if __name__ == "__main__":

    main()
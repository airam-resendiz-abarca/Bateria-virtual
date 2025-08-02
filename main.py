import sys
sys.path.insert(0,'C:\\Users\\aritagamer\\Documents\\python_modules')

import pycli 
import drums
import calibrador









if __name__ == "__main__":

    if pycli.CLI_Commands("-d") != "":
        drums.main()
    elif pycli.CLI_Commands("-c") != "":
        calibrador.main()
    if pycli.CLI_Commands("-t") != "":
        b,r = calibrador.main()
        #print(b)
        #print(r)
        sen_b = pycli.CLI_Commands("sb")
        senseb:float = float(sen_b)
        sen_r = pycli.CLI_Commands("sr")
        senser:float = float(sen_r)
        drums.main(b,r,senseb,senser)

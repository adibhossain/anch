# run these commands before running the script
# pip install scikit-learn
# pip install xgboost

from flask import Flask, request, jsonify
import serial
import pickle
from sklearn.preprocessing import MinMaxScaler

# Load the pre-trained model and scaler from the .pkl files
with open('/home/mongolbarota/Desktop/anchor-eye/raspberry\ pi\ all\ files/trained_model_TRYING.pkl', 'rb') as file:
    do_model = pickle.load(file)

with open('/home/mongolbarota/Desktop/anchor-eye/raspberry\ pi\ all\ files/normalized_model_TRYING.pkl', 'rb') as file:
    do_scaler = pickle.load(file)

with open('/home/mongolbarota/Desktop/anchor-eye/raspberry\ pi\ all\ files/NITRATE_trained_model_TRYING.pkl', 'rb') as file:
    nit_model = pickle.load(file)

with open('/home/mongolbarota/Desktop/anchor-eye/raspberry\ pi\ all\ files/nitrate_normalized_model_TRYING.pkl', 'rb') as file:
    nit_scaler = pickle.load(file)

# Define a function to preprocess and make predictions using the loaded model
def predict(input_data,model,scaler):
    # Normalize the input data using the loaded scaler
    normalized_data = scaler.transform(input_data)

    # Make predictions using the normalized data
    prediction = model.predict(normalized_data)

    return prediction

# Configure the serial port
ser = serial.Serial('/dev/ttyACM0', 9600)  # Replace '/dev/ttyUSB0' with the correct port for your Arduino
ser.timeout = 1  # Set a timeout value for reading from the serial port

app = Flask(__name__)

@app.route('/api/connect', methods = ['GET'])

def connect():
    return "connected";

@app.route('/api/bat', methods = ['GET'])

def bat():
	say="v";
	ser.write(say.encode())
	line = ser.readline().decode().strip()
	lop = True
	while lop:
		if len(line)>0:
			data = {
				'Battery':line.strip()
			}
			lop = False
		else:
			print('painai')
			line = ser.readline().decode().strip()
			data = {
				'Battery':'0'
			}
	return jsonify(data);

@app.route('/api/hello', methods = ['GET'])

def hello():
	pp1 = request.args.get('p1')
	ser.write(pp1.encode())
	line = ser.readline().decode().strip()  # Read a line of data from the serial port and decode it
	lop = True
	while lop:
		if len(line)>0:
			sensor_data = line.split(":")
			temp=float(sensor_data[1].strip())
			ph=float(sensor_data[3].strip())
			turb=float(sensor_data[5].strip())
			input_data = [[temp,turb,ph]]
			ret=predict(input_data,do_model,do_scaler)
			do=ret[0]
			do=round(do,2)
			print(do)
			ret=predict(input_data,nit_model,nit_scaler)
			nit=ret[0]
			nit=round(nit,2)
			print(nit)
			data = {
				sensor_data[0].strip():sensor_data[1].strip(),
				sensor_data[2].strip():sensor_data[3].strip(),
				sensor_data[4].strip():sensor_data[5].strip(),
				'do':str(do),
				'nit':str(nit),
			}
			lop = False
		else:
			print('painai')
			line = ser.readline().decode().strip()
			data = {
			'garbage':'garbage',
			}
	return jsonify(data);

@app.route('/api/control', methods = ['GET'])

def control():
	pp1 = request.args.get('p1')
	pp2 = request.args.get('p2')
	pp = pp1 + ':' + pp2
	ser.write(pp.encode())
	line = ser.readline().decode().strip()
	lop = True
	while lop:
		if len(line)>0:
			lop = False
		else:
			print('painai')
			line = ser.readline().decode().strip()
	return line.strip()+" = u cant control me ;) "+pp

@app.route('/get_length', methods=['GET'])
def get_length():
    a = '-1.0'
    b = '-1.0'
    c = '-1.0'
    filename = "/home/mongolbarota/Desktop/anchor-eye/raspberry\ pi\ all\ files/object_dimensions.txt"
    try:
        variable1 = '-1.0'
        variable2 = '-1.0'
        variable3 = '-1.0'
        with open(filename, "r") as file:
            line = file.readline().strip()
            values = line.split(",")
            if len(values) != 3:
                raise ValueError("Invalid number of values in the file.")
            variable1, variable2, variable3 = values
            print("Variable 1:", variable1)
            print("Variable 2:", variable2)
            print("Variable 2:", variable3)
            a = variable1
            b = variable2
            c = variable3
    except FileNotFoundError:
        print(f"File '{filename}' not found.")
    except ValueError as e:
        print("Error:", str(e))
    except Exception as e:
        print("An error occurred:", str(e))
    response = {
        'message': 'Data received successfully',
        'avg_length': a,
        'avg_width': b,
        'avg_weight': c,
    }
    return jsonify(response)

if __name__ == '__main__' :
	app.run(host='0.0.0.0', port=5000)

ser.close()  # Close the serial port when done

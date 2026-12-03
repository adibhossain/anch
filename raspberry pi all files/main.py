import cv2

classNames = []
classFile = "/home/mongolbarota/Desktop/anchor-eye/raspberry\ pi\ all\ files/coco.names"
with open(classFile, "rt") as f:
    classNames = f.read().rstrip("\n").split("\n")

configPath = "/home/mongolbarota/Desktop/anchor-eye/raspberry\ pi\ all\ files/ssd_mobilenet_v3_large_coco_2020_01_14.pbtxt"
weightsPath = "/home/mongolbarota/Desktop/anchor-eye/raspberry\ pi\ all\ files/frozen_inference_graph.pb"

net = cv2.dnn_DetectionModel(weightsPath, configPath)
net.setInputSize(320, 320)
net.setInputScale(1.0 / 127.5)
net.setInputMean((127.5, 127.5, 127.5))
net.setInputSwapRB(True)


def saveObjectImages(img, objectInfo, output_dir):
    for idx, (box, className) in enumerate(objectInfo):
        x, y, w, h = box
        object_image = img[y:y + h, x:x + w]
        image_path = f"{output_dir}/{className}_{idx}.jpg"
        cv2.imwrite(image_path, object_image)
        print(f"Saved {className} image to {image_path}")  # Print the path of each saved image


def getObjects(img, thres, nms, draw=True, objects=[]):
    classIds, confs, bbox = net.detect(img, confThreshold=thres, nmsThreshold=nms)
    if len(objects) == 0:
        objects = classNames
    objectInfo = []
    if len(classIds) != 0:
        for classId, confidence, box in zip(classIds.flatten(), confs.flatten(), bbox):
            className = classNames[classId - 1]
            if className in objects:
                objectInfo.append([box, className])
                if draw:
                    cv2.rectangle(img, box, color=(0, 255, 0), thickness=2)
                    cv2.putText(img, classNames[classId - 1].upper(), (box[0] + 10, box[1] + 30),
                                cv2.FONT_HERSHEY_COMPLEX, 1, (0, 255, 0), 2)
                    cv2.putText(img, str(round(confidence * 100, 2)), (box[0] + 200, box[1] + 30),
                                cv2.FONT_HERSHEY_COMPLEX, 1, (0, 255, 0), 2)

    return img, objectInfo


def saveToTextFile(filename, avg_length, avg_width, avg_weight):
    with open(filename, 'w') as file:
        file.write("{:.2f},".format(avg_length))
        file.write("{:.2f},".format(avg_width))
        file.write("{:.2f}".format(avg_weight))


if __name__ == "__main__":
    cap = cv2.VideoCapture(0)
    cap.set(3, 640)
    cap.set(4, 480)
    output_dir = "/home/mongolbarota/Desktop/anchor-eye/raspberry\ pi\ all\ files/object_images"
    text_filename = "/home/mongolbarota/Desktop/anchor-eye/raspberry\ pi\ all\ files/object_dimensions.txt"
    saveToTextFile(text_filename, 0.0, 0.0, 0.0)
    total_length = 0
    total_width = 0
    count = 0

    while True:
        success, img = cap.read()
        result, objectInfo = getObjects(img, 0.45, 0.2, objects=['fish'])
        saveObjectImages(img, objectInfo, output_dir)
        #cv2.imshow("Output", img)

        for info in objectInfo:
            box, className = info
            x, y, w, h = box
            if className == "fish":
                # Draw rectangle
                cv2.rectangle(img, (x, y), (x + w, y + h), (0, 255, 0), 3)

                # Perform contour analysis
                object_image = img[y:y + h, x:x + w]
                gray = cv2.cvtColor(object_image, cv2.COLOR_BGR2GRAY)
                ret, thresh = cv2.threshold(gray, 127, 255, 0)
                contours, hierarchy = cv2.findContours(thresh, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
                largest_contour = max(contours, key=cv2.contourArea)
                x, y, w, h = cv2.boundingRect(largest_contour)

                # Calculate length and width
                length = w * 0.065
                width = h * 0.065

                # Swap length and width if length is lesser than width
                if length < width:
                    length, width = width, length

                # Skip iteration if length or width is less than the threshold
                if length < 10 and width < 5:
                    continue

                # Display or output the length and width
                print(f"Length: {length:.2f} cm , Width: {width:.2f} cm")

                # Update cumulative length and width
                total_length += length
                total_width += width
                count += 1
                avg_length = total_length / count
                avg_width = total_width / count
                avg_weight = ((avg_length / 2.54) * (avg_width / 2.54) * (avg_length / 2.54) * 453.6) / 800
                print(f"Final Average Length: {avg_length:.2f} cm")
                print(f"Final Average Width: {avg_width:.2f} cm")
                print(f"Final Average Weight: {avg_weight:.2f} g")

                # Save final average length and width to text file
                avg_weight = ((avg_length / 2.54) * (avg_width / 2.54) * (avg_length / 2.54) * 453.6) / 800
                saveToTextFile(text_filename, avg_length, avg_width, avg_weight)

        # Check if 'q' key is pressed
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    # Calculate final average length and width


    cap.release()
    cv2.destroyAllWindows()

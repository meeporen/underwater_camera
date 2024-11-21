import os
from collections import Counter

import cv2
import streamlit as st
from PIL import Image, ImageDraw
from streamlit_image_coordinates import streamlit_image_coordinates as sic
import json
import datetime
from board_defect.main_code_board_defect import *
from board_defect.autopoint import *
import math


import argparse
import sys

import cv2
import numpy as np

from pyorbbecsdk import *
from examples.utils import frame_to_bgr_image

ESC_KEY = 27
MIN_DEPTH = 20  
MAX_DEPTH = 10000

def del_pycache():
    directory_path = '/home/dobryydenechek/Документы/underwater_camera/board_defect/__pycache__'
    try:
        # Проверяем, существует ли директория
        if not os.path.exists(directory_path):
            print(f"Директория {directory_path} не существует.")
            return False
        
        # Удаляем директорию и все её содержимое
        os.rmdir(directory_path)
        
        print(f"Директория {directory_path} успешно удалена.")
        return True
    
    except OSError as e:
        print(f"Ошибка при удалении директории: {e}")
        return False

def main_menu(logo1_url, logo2_url):
    del_pycache()
    st.markdown(
    f"""
    <style>
    .header {{
        display: flex;
        text-align: left;
        justify-content: space-between;
        align-items: center;
    }}
    .logos {{
        display: flex;
        gap: 30px; /* Расстояние между логотипами */
        margin-right: 20px;
    }}
    .logo {{
        width: 80px; /* Укажите нужный размер логотипов */
    }}
    </style>
    <div class="header">
        <h1>Подводный измеритель размеров по камере</h1>
        <div class="logos">
            <img src="{logo1_url}" class="logo">
            <img src="{logo2_url}" class="logo">
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

    # Подзаголовок
    st.write("##### для ООО «Центр робототехники»")

    # Инструкция
    st.write("## Инструкция по пользованию приложением")
    st.write("""
    #### Главная страница:
    - Ознакомьтесь с названием и назначением приложения.
    - Убедитесь, что необходимое оборудование подключено.

    #### Переход к измерениям:
    - Нажмите на кнопку **"Перейти к измерениям"**, чтобы перейти к основному функционалу.

    #### Процесс измерения:
    - На странице измерений настройте параметры для работы устройства:
    - Выберите параметры камеры (разрешение, угол обзора и т. д.).
    - Убедитесь, что устройство корректно откалибровано.
    - Нажмите кнопку **"Начать измерение"**, чтобы получить данные.

    #### Сохранение результатов:
    - После завершения измерения сохраните результаты:
    - Нажмите кнопку **"Сохранить"**.
    - Укажите путь для сохранения файла или выберите предложенный.

    #### История измерений:
    - Перейдите в раздел **"История измерений"** через боковую панель для просмотра ранее сохранённых данных.
    - Вы можете скачать результаты или удалить ненужные записи.

    #### Анализ данных:
    - Используйте инструменты анализа внутри приложения для обработки измерений.
    - Сравните результаты с предыдущими измерениями для получения полной картины.

    #### Обратная связь:
    - Если у вас возникли вопросы или проблемы, обратитесь в техническую поддержку или ознакомьтесь с документацией.
    """, key = 'text')
    # Кнопка
    st.write("\n\n")
    #st.button("Перейти к измерениям", key="measurement_button")
    
    if st.button("Перейти к измерениям"):
        st.session_state["page"] = "measurements"
        st.rerun()

class TemporalFilter:
    def __init__(self, alpha):
        self.alpha = alpha
        self.previous_frame = None

    def process(self, frame):
        if self.previous_frame is None:
            result = frame
        else:
            result = cv2.addWeighted(frame, self.alpha, self.previous_frame, 1 - self.alpha, 0)
        self.previous_frame = result
        return result

def measurement_window():
    del_pycache()
    
    st.title('Трансляция камеры')
        
    if "paused" not in st.session_state:
        st.session_state["paused"] = False
    
    if 'points' not in st.session_state:
        st.session_state['points'] = []
    
    if 'flag' not in st.session_state:
        st.session_state['flag'] = True
    
    if 'flag' not in st.session_state:
        st.session_state['frame'] = []

    
    if st.session_state['flag'] == True:
        # stream(st.session_state['flag'])
        stream_gemini(st.session_state['flag'], sys.argv[1:])
    
    title = st.text_input("Введите название объекта:", key = 'title')
    # point_coord  = np.array(st.session_state["points"])
    

    identical_names(title)

    if st.button("Сохранить", key = 'save'):
        print('))))))', st.session_state["points"][0][0])
        size = calc_dist(st.session_state["depth_data"], st.session_state["points"])
        if identical_names(title) == 1:
            st.error (f"Объект {title} уже есть, пожалуйста, измените название объекта.")
        else:
            save_object(title, size)
            st.success("Объект успешно сохранен!")
        
    create_frame()
    



def create_file():
    del_pycache()
    data = {}

    with open('test.json', "w") as json_file:
        json.dump(data, json_file, indent=8)  
    return


def save_object(name, size):
    del_pycache()
    today = datetime.datetime.today()
    new_object = {
        "time": str(today.strftime("%d/%m/%Y %H:%M:%S")),
        "size": size
    }
    
    data = json.load(open("test.json"))
    data[name] = new_object
    
    with open('test.json', "w") as json_file:
        json.dump(data, json_file, indent=4)
        
    return


def identical_names(name):
    del_pycache()
    with open('test.json') as f:
        json_list = json.load(f)
        
    if name in json_list:
        return 1

def clear_text():
    st.session_state.text = ""


# def get_dots_coords(point: tuple[int, int]) -> tuple[int, int, int, int]:
def get_dots_coords(point):

    center = point
    #print(center)
    radius = 3

    return (
        center[0] - radius,
        center[1] - radius,
        center[0] + radius,
        center[1] + radius,
    )
    
    
def create_frame():
    del_pycache()
    continue_button = st.button("Новый объект")
    
    if not continue_button and len(st.session_state['points']) <= 2:
        img = Image.fromarray(st.session_state['frame'])
        draw = ImageDraw.Draw(img)
        
        
        for point in st.session_state["points"]:
            print('*******', st.session_state["points"])
            coords = get_dots_coords(point)
            draw.ellipse(coords, fill="red")
            # size_obj = calc_dist(st.session_state["point_cloud_frame"], st.session_state["points"])
        
        
        value = sic(img, key="pil")
        print('!!!!!!!', value)
        if value is not None:
            point = value["x"], value["y"]
            print(point)
            if point not in st.session_state["points"]:
                new_point = mouse_callback(value['x'], value['y'], True, True, st.session_state["contours"])
                st.session_state["points"].append(new_point)
                del st.session_state['pil']
                st.rerun()
        else:
            pass
    elif continue_button:
        del st.session_state["points"], st.session_state["frame"], st.session_state["flag"], st.session_state["paused"]


# def stream(flag):
#     # Контейнер для отображения видео
#     frame_placeholder = st.empty()

#     # Кнопка "Пауза" отображается вне основного цикла
#     button_placeholder = st.empty()
#     if button_placeholder.button("Пауза" if not st.session_state["paused"] else "Продолжить"):
#         st.session_state["paused"] = not st.session_state["paused"]

#     if not st.session_state['paused'] or flag:
#         # Захват видео с камеры
#         cap = cv2.VideoCapture(0)

#         while cap.isOpened():
#             ret, frame = cap.read()
#             if not ret:
#                 st.write("The video capture has ended.")
#                 break

#             # Преобразуем цветной формат и отображаем поток
#             frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
#             frame, contours = process_frame(frame)
#             if not st.session_state['paused']:
#                 frame_placeholder.image(frame, channels="RGB", width=800)
#             else:
#                 # Сохраняем текущий кадр при паузе
#                 st.session_state["frame"] = frame
#                 st.session_state["flag"] = False
#                 st.session_state["contours"] = contours
#                 break
#         cap.release()
#         cv2.destroyAllWindows()

def most_unique_elements(list_):
    lists = [list_, [0]]
    freq_list = [Counter(lst) for lst in lists]
    max_freq = max(freq_list, key=len)
    return list(max_freq.keys())

def calc_median(dst):
    global medianDistArray, medianDist
    medianDistArray.append(dst)
    if len(medianDistArray) > 25:
        medianDist = most_unique_elements(medianDistArray)[0]
        medianDistArray.clear()
    return medianDist

def calc_dist(depth_data, points):
    print("IN CALC DIST")
    points = [points[0], points[1]]
    # z = depth_data[points[0], points[1]]
    print(depth_data.shape)
    print(points[0])
    if points:
        x1 = depth_data[points[0][1], points[0][0]][0]
        y1 = depth_data[points[0][1], points[0][0]][1]
        z1 = depth_data[points[0][1], points[0][0]][2]
        x2 = depth_data[points[1][1], points[1][0]][0]
        y2 = depth_data[points[1][1], points[1][0]][1]
        z2 = depth_data[points[1][1], points[1][0]][2]
        # x1 = points[0][0]
        # y1 = points[0][1]
        # z1 = depth_data[x1, y1]

        print(z1)
        print(z2)
        dst = round(math.sqrt((x1 - x2) ** 2 + (y1 - y2) ** 2 + (z1 - z2) ** 2) * 1000)
        print(dst)
        return calc_median(dst)
    else:
        return 0

def stream_gemini(flag, argv):
    del_pycache()
    pipeline = Pipeline()
    temporal_filter = TemporalFilter(alpha=0.5)
    device = pipeline.get_device()
    device_info = device.get_device_info()
    device_pid = device_info.get_pid()
    config = Config()
    parser = argparse.ArgumentParser()
    parser.add_argument("-m", "--mode",
                        help="align mode, HW=hardware mode,SW=software mode,NONE=disable align",
                        type=str, default='HW')
    parser.add_argument("-s", "--enable_sync", help="enable sync", type=bool, default=True)
    args = parser.parse_args()
    align_mode = args.mode
    enable_sync = args.enable_sync
    try:
        profile_list = pipeline.get_stream_profile_list(OBSensorType.COLOR_SENSOR)
        color_profile = profile_list.get_default_video_stream_profile()
        config.enable_stream(color_profile)
        profile_list = pipeline.get_stream_profile_list(OBSensorType.DEPTH_SENSOR)
        assert profile_list is not None
        depth_profile = profile_list.get_default_video_stream_profile()
        assert depth_profile is not None
        # print("color profile : {}x{}@{}_{}".format(color_profile.get_width(),
        #                                            color_profile.get_height(),
        #                                            color_profile.get_fps(),
        #                                            color_profile.get_format()))
        # print("depth profile : {}x{}@{}_{}".format(depth_profile.get_width(),
        #                                            depth_profile.get_height(),
        #                                            depth_profile.get_fps(),
        #                                            depth_profile.get_format()))
        config.enable_stream(depth_profile)
    except Exception as e:
        print(e)
        return
    if align_mode == 'HW':
        if device_pid == 0x066B:
            # Femto Mega does not support hardware D2C, and it is changed to software D2C
            config.set_align_mode(OBAlignMode.SW_MODE)
        else:
            config.set_align_mode(OBAlignMode.HW_MODE)
    elif align_mode == 'SW':
        config.set_align_mode(OBAlignMode.SW_MODE)
    else:
        config.set_align_mode(OBAlignMode.DISABLE)
    if enable_sync:
        try:
            pipeline.enable_frame_sync()
        except Exception as e:
            print(e)
    try:
        pipeline.start(config)
    except Exception as e:
        print(e)
        return
    

    frame_placeholder = st.empty()

    # Кнопка "Пауза" отображается вне основного цикла
    button_placeholder = st.empty()
    if button_placeholder.button("Пауза" if not st.session_state["paused"] else "Продолжить"):
        st.session_state["paused"] = not st.session_state["paused"]

    if not st.session_state['paused'] or flag:
        while True:
            frames: FrameSet = pipeline.wait_for_frames(100)
            if frames is None:
                continue
            color_frame = frames.get_color_frame()
            if color_frame is None:
                continue
            # covert to RGB format
            color_image = frame_to_bgr_image(color_frame)
            if color_image is None:
                print("failed to convert frame to image")
                continue
            depth_frame = frames.get_depth_frame()
            if depth_frame is None:
                continue

            


            # align_filter = AlignFilter(align_to_stream=OBStreamType.COLOR_STREAM)
            # frame = align_filter.process(frames)
            # has_color_sensor = False
            # try:
            #     profile_list = pipeline.get_stream_profile_list(OBSensorType.COLOR_SENSOR)
            #     if profile_list is not None:
            #         color_profile = profile_list.get_default_video_stream_profile()
            #         config.enable_stream(color_profile)
            #         has_color_sensor = True
            # except OBError as e:
            #     print(e)
            # # frame = align_filter.process(frames)
            # point_cloud_filter = PointCloudFilter()
            # camera_param = pipeline.get_camera_param()
            # point_cloud_filter.set_camera_param(camera_param)
            # scale = depth_frame.get_depth_scale()
            # point_cloud_filter.set_position_data_scaled(scale)

            # point_cloud_filter.set_create_point_format(
            #     OBFormat.RGB_POINT if has_color_sensor and color_frame is not None else OBFormat.POINT)
            # point_cloud_frame = point_cloud_filter.process(frame)
            # points = point_cloud_filter.calculate(point_cloud_frame)
            # # print("@@", oints))
            # st.session_state["point_cloud_frame"] = np.array(points)


            width = depth_frame.get_width()
            height = depth_frame.get_height()
            print(width)
            print(height)
            print(width * height)
            scale = depth_frame.get_depth_scale()

            depth_data = np.frombuffer(depth_frame.get_data(), dtype=np.uint16)
            depth_data = depth_data.reshape((height, width))
            depth_data = depth_data.astype(np.float32) * scale

            
            depth_data = np.where((depth_data > MIN_DEPTH) & (depth_data < MAX_DEPTH), depth_data, 0)
            depth_data = depth_data.astype(np.uint16)
            # Apply temporal filtering
            depth_data = temporal_filter.process(depth_data)

            st.session_state["depth_data"] = np.array(depth_data)

            depth_image = cv2.normalize(depth_data, None, 0, 255, cv2.NORM_MINMAX, dtype=cv2.CV_8U)
            depth_image = cv2.applyColorMap(depth_image, cv2.COLORMAP_JET)
            # overlay color image on depth image
            depth_image = cv2.addWeighted(color_image, 0.5, depth_image, 0.5, 0)
            # cv2.imshow("SyncAlignViewer ", depth_image)

            depth_image = cv2.cvtColor(depth_image, cv2.COLOR_BGR2RGB)
            depth_image, contours = process_frame(depth_image)

            if not st.session_state['paused']:
                frame_placeholder.image(depth_image, channels="RGB", width=800)
                # st.session_state["frame"] = depth_image
            else:
                # Сохраняем текущий кадр при паузе
                st.session_state["frame"] = depth_image
                st.session_state["flag"] = False
                st.session_state["contours"] = contours
                break
        # cap.release()
        cv2.destroyAllWindows()
    
if __name__ == '__main__':
    del_pycache()
    logo1_url = "https://static.tildacdn.com/tild6233-3463-4638-b538-316661656262/Group_277132226.svg"
    logo2_url = "https://lh5.googleusercontent.com/proxy/m--gX8s53PHjWyQu2N9hzN6nxVDua3KVbvWJbRWYKrXsSesft3S16ZN04mokdzZf5djYegQG-vxagH_8HsS8IntftnzMAUyFl61kKt2KggURRzcLIA"
    try:
        with open('test.json', "r") as json_file:
            pass
    except FileNotFoundError:
        create_file()

    with open('test.json') as f:
        objects_list = json.load(f)

    with st.sidebar:
        if st.button("🏠 Главная страница", key="home-button", help="Нажмите, чтобы перейти на главную страницу"):
            for key in st.session_state.keys():
                del st.session_state[key]
            st.rerun()
            

        if st.button("📏 Измерение",  key="measuring-button", help="Нажмите, чтобы начать измерение объектов"):
            st.session_state.text = ''
            st.session_state["page"] = "measurements"
            st.rerun()
        
        object_name = st.selectbox("⏱️ История измерения", list(objects_list.keys()))
        if object_name in objects_list:  
            st.sidebar.write(f"Размер объекта: {object_name}")
            object_list = objects_list[object_name]
            st.sidebar.write(f"- Время: {object_list['time']}")
            st.sidebar.write(f"- Размер: {object_list['size']}")
            
        if st.button("🗑️ Удалить историю", key="delete-history-button", help="Нажмите, чтобы очистить историю", type = "secondary"):
            create_file()
            st.success("История успешно удалена.")

    if "page" not in st.session_state:
        st.session_state["page"] = "main"

    if st.session_state["page"] == "main": # вызов главного меню
        main_menu(logo1_url, logo2_url)
        
    elif st.session_state["page"] == "measurements": # Вызов рабочего пространства
        measurement_window()
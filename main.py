import logging
from abc import ABC, abstractmethod
from typing import List, Optional

# Cấu hình logging
logging.basicConfig(
    level=logging.INFO,
    format='%(message)s'
)
logger = logging.getLogger(__name__)

# ==================== LỚP CƠ SỞ TRỪU TƯỢNG ====================

class BaseDevice(ABC):
    """Lớp cha trừu tượng định nghĩa khung nguyên mẫu cho tất cả thiết bị IoT"""
    
    factory_name = "Rikkei Smart Factory"
    base_maintenance_cost = 1000000
    
    def __init__(self, device_code: str, device_name: str):
        self._device_code = device_code
        self._device_name = device_name
        self.__operating_hours = 0
    
    @property
    def device_code(self) -> str:
        return self._device_code
    
    @property
    def device_name(self) -> str:
        return self._device_name
    
    @device_name.setter
    def device_name(self, name: str):
        """Chuẩn hóa tên thiết bị: in hoa, xóa khoảng trắng thừa"""
        self._device_name = ' '.join(name.strip().split()).upper()
    
    @property
    def operating_hours(self) -> float:
        """Chỉ đọc số giờ vận hành"""
        return self.__operating_hours
    
    @operating_hours.setter
    def operating_hours(self, hours: float):
        if hours < 0:
            raise ValueError("Số giờ chạy không thể âm")
        self.__operating_hours = hours
    
    @staticmethod
    def validate_device_code(device_code: str) -> bool:
        """Kiểm tra mã thiết bị: 10 ký tự, bắt đầu bằng chữ"""
        if len(device_code) != 10:
            return False
        return device_code[0].isalpha() and device_code[1:].isalnum()
    
    @classmethod
    def update_maintenance_cost(cls, new_cost: int):
        """Cập nhật chi phí bảo trì toàn hệ thống"""
        cls.base_maintenance_cost = new_cost
    
    @abstractmethod
    def track_performance(self) -> str:
        """Phương thức trừu tượng: theo dõi hiệu suất"""
        pass
    
    @abstractmethod
    def run_diagnostic(self) -> str:
        """Phương thức trừu tượng: chẩn đoán kỹ thuật"""
        pass
    
    def __add__(self, other: 'BaseDevice') -> float:
        """Toán tử +: cộng gộp số giờ chạy"""
        if not isinstance(other, BaseDevice):
            raise TypeError(f"[Lỗi] (ERR-IOT-04): Lỗi kiểu dữ liệu! Không thể thực hiện toán tử với đối tượng ngoài hệ thống.")
        return self.__operating_hours + other.__operating_hours
    
    def __lt__(self, other: 'BaseDevice') -> bool:
        """Toán tử <: so sánh hao mòn (số giờ chạy)"""
        if not isinstance(other, BaseDevice):
            raise TypeError(f"[Lỗi] (ERR-IOT-04): Lỗi kiểu dữ liệu! Không thể thực hiện toán tử với đối tượng ngoài hệ thống.")
        return self.__operating_hours < other.__operating_hours


# ==================== LỚPS CON ====================

class ProductionRobot(BaseDevice):
    """Robot sản xuất lắp ráp"""
    
    def __init__(self, device_code: str, device_name: str):
        super().__init__(device_code, device_name)
        self.completed_products = 0
    
    def track_performance(self) -> str:
        """Tính hiệu suất OEE (Overall Equipment Effectiveness)"""
        if self.operating_hours == 0:
            oee = 0
        else:
            oee = (self.completed_products / self.operating_hours) * 100 / 100
        return f"Chỉ số hiệu suất thiết bị tổng thể (OEE): {oee:.1f}%"
    
    def run_diagnostic(self) -> str:
        """Cảnh báo nếu sản lượng vượt 10,000 sản phẩm"""
        if self.completed_products > 10000:
            return f"Cảnh báo bảo dưỡng: Sản lượng vượt ngưỡng ({self.completed_products} sản phẩm)"
        return f"Trạng thái bình thường: Sản lượng hiện tại {self.completed_products} sản phẩm"


class ThermalSensor(BaseDevice):
    """Cảm biến nhiệt độ phân xưởng"""
    
    def __init__(self, device_code: str, device_name: str, safety_threshold: float = 80.0):
        super().__init__(device_code, device_name)
        self.current_temperature = 25.0
        self.safety_threshold = safety_threshold
    
    def track_performance(self) -> str:
        """Tính biên độ nhiệt độ"""
        return f"Nhiệt độ hiện tại: {self.current_temperature} độ C"
    
    def run_diagnostic(self) -> str:
        """Cảnh báo nếu nhiệt độ vượt ngưỡng"""
        if self.current_temperature > self.safety_threshold:
            return f"Nguy hiểm: Vượt ngưỡng nhiệt! (Nhiệt độ hiện tại: {self.current_temperature} độ C / Ngưỡng an toàn: {self.safety_threshold} độ C)"
        return f"Trạng thái bình thường: Nhiệt độ {self.current_temperature} độ C (Ngưỡng an toàn: {self.safety_threshold} độ C)"


class HybridSmartActuator(ProductionRobot, ThermalSensor):
    """Thiết bị lai kết hợp Robot và Cảm biến nhiệt (MRO: HybridSmartActuator -> ProductionRobot -> ThermalSensor -> BaseDevice)"""
    
    def __init__(self, device_code: str, device_name: str):
        ProductionRobot.__init__(self, device_code, device_name)
        ThermalSensor.__init__(self, device_code, device_name)
    
    def track_performance(self) -> str:
        """Ghi đè: kết hợp hiệu suất của cả Robot và Cảm biến"""
        robot_perf = ProductionRobot.track_performance(self)
        thermal_perf = ThermalSensor.track_performance(self)
        return f"{robot_perf}\n{thermal_perf}"
    
    def run_diagnostic(self) -> str:
        """Ghi đè: chẩn đoán từ cả Robot và Cảm biến"""
        robot_diag = ProductionRobot.run_diagnostic(self)
        thermal_diag = ThermalSensor.run_diagnostic(self)
        
        if "Cảnh báo" in robot_diag or "Nguy hiểm" in thermal_diag:
            return thermal_diag if "Nguy hiểm" in thermal_diag else robot_diag
        return f"{robot_diag} / {thermal_diag}"


# ==================== CỔNG NGOẠI VI (DUCK TYPING) ====================

class MQTTEngineGateway:
    """Cổng kết nối MQTT Cloud"""
    
    def process_stream(self, device_obj: BaseDevice) -> str:
        return f"[Hệ thống MQTT Engine]: Đang khởi tạo băng thông kết nối dữ liệu IoT...\n" \
               f"Xác thực cổng ngoại vi bằng Duck Typing thành công!\n" \
               f"Dữ liệu của thiết bị {device_obj.device_code} đã được đóng gói và xuất chuỗi luồng thành công."


class ERPReportGateway:
    """Cổng kết nối hệ thống ERP"""
    
    def process_stream(self, device_obj: BaseDevice) -> str:
        return f"[Hệ thống ERP Engine]: Đang đồng bộ dữ liệu...\n" \
               f"Xác thực cổng ngoại vi bằng Duck Typing thành công!\n" \
               f"Dữ liệu của thiết bị {device_obj.device_code} đã được ghi nhập vào hệ thống ERP thành công."


def export_telemetry_data(data_gateway, device_obj: BaseDevice) -> str:
    """Hàm toàn cục lỏng lẻo sử dụng Duck Typing"""
    try:
        return data_gateway.process_stream(device_obj)
    except AttributeError:
        return f"[Lỗi] (ERR-IOT-05): Xung đột kiến trúc! Không thể xuất dữ liệu do cấu hình cổng ngoại vi không tương thích."


# ==================== CHƯƠNG TRÌNH CHÍNH ====================

def main():
    devices_list: List[BaseDevice] = []
    current_device: Optional[BaseDevice] = None
    
    while True:
        print("\n" + "="*50)
        print("RIKKEI SMART FACTORY IOT SIMULATOR")
        print("="*50)
        print("1. Đăng ký thiết bị IoT mới")
        print("2. Xem thông tin thiết bị & MRO")
        print("3. Check-in giờ vận hành & hiệu suất")
        print("4. Thực thi quy trình tự chẩn đoán")
        print("5. Kiểm kê & so sánh tải (Operator Overloading)")
        print("6. Xuất dữ liệu ra cổng ngoại vi")
        print("7. Thoát chương trình")
        print("="*50)
        
        try:
            choice = input("Chọn chức năng (1-7): ").strip()
            
            match choice:
                case "1":
                    # Đăng ký thiết bị IoT mới
                    print("\n--- ĐĂNG KÝ THIẾT BỊ IOT MỚI ---")
                    print("1. Production Robot (Robot sản xuất lắp ráp)")
                    print("2. Thermal Sensor (Cảm biến nhiệt độ)")
                    print("3. Hybrid Smart Actuator (Thiết bị truyền động lai)")
                    
                    device_type = input("Chọn phân loại thiết bị (1-3): ").strip()
                    device_code = input("Nhập mã thiết bị 10 ký tự: ").strip()
                    device_name = input("Nhập tên thiết bị: ").strip()
                    
                    if not BaseDevice.validate_device_code(device_code):
                        print("[Lỗi] (ERR-IOT-01): Mã thiết bị không hợp lệ! Phải gồm đúng 10 ký tự và bắt đầu bằng tiền tố quy định.")
                        continue
                    
                    match device_type:
                        case "1":
                            device = ProductionRobot(device_code, device_name)
                            print(f"[Thành công]: Đăng ký Robot sản xuất thành công!")
                        case "2":
                            device = ThermalSensor(device_code, device_name)
                            print(f"[Thành công]: Đăng ký Cảm biến nhiệt độ thành công!")
                        case "3":
                            device = HybridSmartActuator(device_code, device_name)
                            print(f"[Thành công]: Đăng ký Thiết bị lai Hybrid thành công!")
                        case _:
                            print("[Lỗi] (ERR-IOT-06): Lựa chọn không hợp lệ! Vui lòng nhập đúng số thứ tự chức năng từ 1 đến 7.")
                            continue
                    
                    print(f"Tên thiết bị: {device.device_name}")
                    devices_list.append(device)
                    current_device = device
                
                case "2":
                    # Xem thông tin thiết bị & MRO
                    if current_device is None:
                        print("[Lỗi] (ERR-IOT-02): Thao tác bị từ chối! Hệ thống chưa có thông tin thiết bị hoạt động.")
                        continue
                    
                    print("\n--- THÔNG TIN THIẾT BỊ HIỆN TẠI ---")
                    print(f"Loại thiết bị: {current_device.__class__.__name__}")
                    print(f"Nhà máy: {BaseDevice.factory_name}")
                    print(f"Mã thiết bị: {current_device.device_code}")
                    print(f"Tên thiết bị: {current_device.device_name}")
                    print(f"Số giờ vận hành: {current_device.operating_hours} giờ")
                    
                    if isinstance(current_device, ProductionRobot):
                        print(f"Sản phẩm hoàn thành: {current_device.completed_products} sản phẩm")
                    
                    if isinstance(current_device, ThermalSensor):
                        print(f"Nhiệt độ hiện tại: {current_device.current_temperature} độ C")
                    
                    mro_chain = " -> ".join([cls.__name__ for cls in current_device.__class__.__mro__])
                    print(f"[Hệ thống MRO]: {mro_chain}")
                
                case "3":
                    # Check-in giờ vận hành & hiệu suất
                    if current_device is None:
                        print("[Lỗi] (ERR-IOT-02): Thao tác bị từ chối! Hệ thống chưa có thông tin thiết bị hoạt động.")
                        continue
                    
                    print("\n--- GHI NHẬN SỐ LIỆU VẬN HÀNH ---")
                    
                    try:
                        hours_input = float(input("Nhập số giờ chạy mới phát sinh: ").strip())
                        if hours_input <= 0:
                            raise ValueError("Số giờ chạy phải lớn hơn 0")
                        current_device.operating_hours += hours_input
                        
                        if isinstance(current_device, ProductionRobot):
                            products_input = float(input("Nhập số lượng sản phẩm hoàn thành mới bổ sung: ").strip())
                            if products_input < 0:
                                raise ValueError("Số lượng sản phẩm không thể âm")
                            current_device.completed_products += int(products_input)
                        
                        if isinstance(current_device, ThermalSensor):
                            temp_input = float(input("Nhập nhiệt độ hiện tại: ").strip())
                            current_device.current_temperature = temp_input
                        
                        print("[Thành công]: Đã cập nhật số liệu vận hành.")
                        print(f"Tổng số giờ chạy tích lũy: {current_device.operating_hours} giờ.")
                        print(current_device.track_performance())
                    
                    except ValueError:
                        print("[Lỗi] (ERR-IOT-03): Định dạng dữ liệu sai! Giá trị nhập vào phải là số lớn hơn 0.")
                
                case "4":
                    # Thực thi quy trình tự chẩn đoán
                    if current_device is None:
                        print("[Lỗi] (ERR-IOT-02): Thao tác bị từ chối! Hệ thống chưa có thông tin thiết bị hoạt động.")
                        continue
                    
                    print("\n--- QUY TRÌNH TỰ CHẨN ĐOÁN LỖI KỸ THUẬT ---")
                    diagnostic_result = current_device.run_diagnostic()
                    
                    if "Cảnh báo" in diagnostic_result or "Nguy hiểm" in diagnostic_result:
                        print("[Cảnh báo hệ thống]: Thiết bị phát hiện trạng thái bất thường!")
                        print(f"Kết quả chẩn đoán: {diagnostic_result}")
                    else:
                        print(f"Kết quả chẩn đoán: {diagnostic_result}")
                    
                    print(f"Định mức chi phí bảo trì hệ thống dự kiến: {BaseDevice.base_maintenance_cost:,} VND")
                
                case "5":
                    # Kiểm kê & so sánh tải
                    if current_device is None:
                        print("[Lỗi] (ERR-IOT-02): Thao tác bị từ chối! Hệ thống chưa có thông tin thiết bị hoạt động.")
                        continue
                    
                    if len(devices_list) < 2:
                        print("[Lỗi]: Phải có ít nhất 2 thiết bị để so sánh.")
                        continue
                    
                    print("\n--- KIỂM KÊ & SO SÁNH TẢI (OPERATOR OVERLOADING) ---")
                    print(f"Thiết bị hiện tại (A): {current_device.device_code} (Số giờ chạy: {current_device.operating_hours} giờ)")
                    print("\nDanh sách thiết bị khác:")
                    for i, dev in enumerate(devices_list):
                        if dev != current_device:
                            print(f"{i+1}. {dev.device_code} ({dev.device_name} - Số giờ chạy: {dev.operating_hours} giờ)")
                    
                    try:
                        other_device = None
                        while other_device is None:
                            code_input = input("Chọn mã thiết bị đối ứng (B): ").strip()
                            for dev in devices_list:
                                if dev.device_code == code_input and dev != current_device:
                                    other_device = dev
                                    break
                            if other_device is None:
                                print("Mã thiết bị không hợp lệ. Vui lòng thử lại.")
                        
                        if current_device < other_device:
                            print(f"[Kết quả So sánh (__lt__)]: Hao mòn (số giờ chạy) của thiết bị A ÍT HƠN thiết bị B.")
                        else:
                            print(f"[Kết quả So sánh (__lt__)]: Hao mòn (số giờ chạy) của thiết bị A BẰNG HOẶC LỚN HƠN thiết bị B.")
                        
                        total_hours = current_device + other_device
                        print(f"[Kết quả Tổng hợp (__add__)]: Tổng thời gian tải vận hành của cả 2 thiết bị là: {total_hours} giờ.")
                    
                    except TypeError as e:
                        print(str(e))
                
                case "6":
                    # Xuất dữ liệu ra cổng ngoại vi
                    if current_device is None:
                        print("[Lỗi] (ERR-IOT-02): Thao tác bị từ chối! Hệ thống chưa có thông tin thiết bị hoạt động.")
                        continue
                    
                    print("\n--- XUẤT DỮ LIỆU VẬN HÀNH RA CỔNG NGOẠI VI ---")
                    print("1. Xuất dữ liệu qua cổng MQTT (Cloud Stream)")
                    print("2. Đồng bộ số liệu vào hệ thống quản trị ERP")
                    
                    gateway_choice = input("Chọn cổng kết nối ngoại vi (1-2): ").strip()
                    
                    match gateway_choice:
                        case "1":
                            gateway = MQTTEngineGateway()
                        case "2":
                            gateway = ERPReportGateway()
                        case _:
                            print("[Lỗi] (ERR-IOT-06): Lựa chọn không hợp lệ! Vui lòng nhập đúng số thứ tự chức năng từ 1 đến 7.")
                            continue
                    
                    print("\n" + export_telemetry_data(gateway, current_device))
                
                case "7":
                    # Thoát chương trình
                    print("\nCảm ơn bạn đã sử dụng hệ thống Quản lý Thiết bị Rikkei Smart Factory IoT Pro!")
                    break
                
                case _:
                    print("[Lỗi] (ERR-IOT-06): Lựa chọn không hợp lệ! Vui lòng nhập đúng số thứ tự chức năng từ 1 đến 7.")
        
        except KeyboardInterrupt:
            print("\n\nChương trình bị dừng bởi người dùng.")
            break
        except Exception as e:
            print(f"[Lỗi]: {str(e)}")


if __name__ == "__main__":
    main()
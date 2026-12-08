# QUESTO è UN NODO CHE SIMULA UN SENSORE LIDAR 

import math
import rclpy

from rclpy.node import Node
from sensor_msgs.msg import LaserScan

class LidarTestPublisher(Node):
    def __init__(self):
        super().__init__('lidar_test_publisher')

        self.declare_parameter('obstacle_distance', 0.3)

        self.obstacle_distance = self.get_parameter(
            'obstacle_distance'
        ).value

        self.publisher = self.create_publisher(
            LaserScan, # Tipo di messaggio
            '/scan', # nome del topic
            10
        )

        # Creo un timer che pubblica ogni 0.1 secondi
        self.timer = self.create_timer(0.1, self.publish_scan)

        self.get_logger().info(f'LiDAR test publisher started at'
                               f'{self.obstacle_distance} m')

    def publish_scan(self):
        msg = LaserScan() # Creo un messaggio e lo riempo con i dati
        # che dovrebbero venire dal sensore

        msg.header.stamp = self.get_clock().now().to_msg()
        # Indica quando è stata generata la scansione
        msg.header.frame_id = 'laser'
        # Indica il sistema di riferimento rispetto al quale sono espresse le misurazioni
        # laser è il nome del frame
        # In un robot reale, questo frame dovrebbe essere collegato correttamente al frame
        # del robot tramite TF2

        msg.angle_min = -math.pi
        msg.angle_max = math.pi
        msg.angle_increment = 2.0 * math.pi /360 # incremento di 1 grado

        msg.range_min = 0.12
        msg.range_max = 10.0 
        # Valori entro i quali consideriamo valide le misurazioni

         # 360 misurazioni: inizialmente nessun ostacolo vicino
        msg.ranges = [5.0] * 360 # creo una lista di 360 elementi, ed ogni elemento è una distanza
        # ad un determinato angolo; inizialmente assegniamo a tutte le misurazioni il valore di 5 m

        # Ostacolo a 30 cm, proprio davanti al robot
        msg.ranges[180] = 0.3 # sostituiamo la 180 esima misurazione con 0.3 m, ovvero un ostacolo
        # partendo da -180, la 180 posizione corrisponde alla zona frontale

        self.publisher.publish(msg) # pubblico il messaggio

def main(args=None):
    rclpy.init(args=args)
    node = LidarTestPublisher()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass

    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
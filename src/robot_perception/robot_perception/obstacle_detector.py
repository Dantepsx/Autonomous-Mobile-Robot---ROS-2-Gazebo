# QUESTO NODO SERVE A RICEVERE I DATI DEL LiDAR,
# CONSIDERARE SOLO LA ZONA DAVANTI AL ROBOT, INDIVIDUARE
# LA DISTANZA MINIMA DAGLI OSTACOLI, VERIFICARE SE UN OSTACOLO
# è PIù VICINO DELLA DISTANZA DI SICUREZZA, E PUBBLICARE TRUE O FALSE

import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import LaserScan # è un tipo di messaggio che contiene misurazioni LiDAR

# LaserScan contiene un array, msg.ranges, di cui ogni elemento rappresenta una distanza
# rilevata, ed al suo interno ci sono anche 

# msg.angle_min = angolo di prima misurazione
# msg.angle_increment = incremento angolare tra 2 misurazioni consecutive
# msg.range_min = distanza minima valida del sensore
# msg.range_max = distanza massima valida del sensore

from std_msgs.msg import Bool # messaggio che contiene valore booleano
import math

class ObstacleDetector(Node):

    def __init__(self):
        super().__init__('obstacle_detector')

        self.declare_parameter('safety_distance', 0.5) # Definisco un parametro con valore fisso 0.5

        self.safety_distance = self.get_parameter(
            'safety_distance'
        ).value

        # Qui invece creo un subscriber, con

        self.subscription = self.create_subscription(
            LaserScan, # Tipo di messaggio ricevuto
            '/scan', # Nome del topic
            self.scan_callback, # Funzione chiamata quando arriva un messaggio
            qos_profile_sensor_data # profondità della coda
        )

        # Serve a comunicare la presenza di un ostacolo

        self.publisher = self.create_publisher(
            Bool, # Tipo di messaggio
            '/obstacle_detected', # nome del topic
            10 # profondità della coda
        )

        # Quindi riceve i dati da LaserScan e li pubblica su Bool

        self.get_logger().info('Obstacle Detector started')

    def scan_callback(self, msg): # msg contiene tutte le info della scansione
        # Funzion che viene eseguita ogni volta che arriva una scansione LiDAR

        front_ranges = [] # Lista in cui inseriamo le distanze misurate nella zona frontale del robot

        for i, distance in enumerate(msg.ranges):
            angle = msg.angle_min + i * msg.angle_increment

            if abs(angle) <= math.radians(30): # Analizzo solo il settore frontale compreso tra +-30
                if math.isfinite(distance): # Verifica che la distanza sia un numero finito (nessun ostacolo = inf)
                    if msg.range_min <= distance <= msg.range_max: # La distanza deve essere nel range valido del sensore
                        front_ranges.append(distance) # Se supero i controlli, aggiungo la distanza alla lista

        # Qui parte la logica decisionale

        obstacle = Bool() # messaggio booleano
        obstacle.data = (
            min(front_ranges) < self.safety_distance # Cerca la minima distanza tra quelle rilevate
            # se minore di quella di sicurezza restituisce true, altrimenti false
            if front_ranges else False # se non abbiamo una misura valida, consideriamo l'ostacolo assente
        )

        self.publisher.publish(obstacle) # Pubblica il risultato sul topic

def main(args=None):
    rclpy.init(args=args)
    node = ObstacleDetector() # creo il nodo

    try:
        rclpy.spin(node)
    except KeyboardInterrupt: # gestisce l'interruzione da tastiera
        pass

    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()


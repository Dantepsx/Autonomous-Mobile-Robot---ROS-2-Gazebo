import rclpy
from rclpy.node import Node
from std_msgs.msg import Bool
from geometry_msgs.msg import Twist
import math
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import LaserScan

class ObstacleAvoidance(Node):

    def __init__(self):
        super().__init__('obstacle_avoidance_node')

        self.stop_distance = 0.60 # distanza sotto la quale iniziare a girare
        self.clear_distance = 0.85 # distanze oltre la quale considerare libero il percorso

        self.state = 'FORWARD' # stato corrente del robot
        self.turn_direction = 1.0 # 1 sinistra, -1 destra
        self.turn_ticks = 0 # Numero di cicli trascorsi durante la rotazione 

        self.front_distance = None
        self.left_distance = None
        self.right_distance = None

        # Funzione che riceve lo stato degli ostacoli
        self.subscription = self.create_subscription(
            LaserScan, # Tipo di messaggio
            '/scan', # Nome del topic
            self.scan_callback,
            qos_profile_sensor_data
        )

        # Funzione per inviare comandi di movimento al robot
        self.publisher = self.create_publisher(
            Twist, # Tipo di messaggio
            '/cmd_vel', # nome del topic
            10
        )

        # Pubblica un comando ogni 10 secondi
        self.timer = self.create_timer(0.1, self.control_loop)

        self.get_logger().info('Obstacle Avoidance started')

    def sector_distance(self, msg, min_angle, max_angle):
        distances = []

        # Scorre tutti i valori di msg.ranges, e per ogni distanza
        # Calcola l'angolo corrispondente
        # Verifica che appartenga al settore richiesto
        # Scarta valori non validi
        # Inserisce i valori validi nella lista distances

        for i, distance in enumerate(msg.ranges):
            angle = msg.angle_min + i * msg.angle_increment

            if min_angle <= angle <= max_angle:
                if math.isfinite(distance):
                    if msg.range_min <= distance <= msg.range_max:
                        distances.append(distance)

        if not distances:
            return msg.range_max

        distances.sort() # Ordina le distanze, 
        # Per il settore frontale usiamo il valore più prudente
        # Per i lati usiamo la mediana, meno sensibile al rumore

        if min_angle <= 0 <= max_angle:
            return distances[0] # e per il settore frontale restituisce la più piccola

        # Per i settori laterali restituisce la mediana
        return distances[len(distances) // 2]

    def scan_callback(self, msg): # msg contiene tutti i dati del lidar, angoli, distance, distanza min e max

        # In questa funzione suddivido il lidar in 3 zone:
        # Davanti : +- 25
        # 35 -> 100 sinistra
        # -35 -> -100 destra
        # Così il robot può confrontare la distanza disponibile ai 2 lati
        
        self.front_distance = self.sector_distance(
            msg, math.radians(-25), math.radians(25)
        )
   
        self.left_distance = self.sector_distance(
            msg, math.radians(35), math.radians(100)
        )

        self.right_distance = self.sector_distance(
            msg, math.radians(-100), math.radians(-35)
        )

    def control_loop(self):
        cmd = Twist()

        # Non muovere il robot finché non arriva una scansione

        if self.front_distance is None:
            self.publisher.publish(cmd)
            return

        if self.state == 'FORWARD': # Il robot può trovarsi in 2 stadi: FORWARD e TURNING

            if self.front_distance < self.stop_distance: # Se mi trovo davanti ad un ostacolo, passo a turning
                self.state = 'TURNING'

                # Ora scelgo il lato con più spazio libero
                if self.left_distance >= self.right_distance:
                    self.turn_direction = 1.0
                else:
                    self.turn_direction = -1.0

                self.turn_ticks = 0

                self.get_logger().info(
                    f'Ostacolo! Giro verso '
                    f'{"sinistra" if self.turn_direction > 0 else "destra"}'
                )

            else:
                cmd.linear.x = 0.2 # Avanza a 0.2 m/s

        elif self.state == 'TURNING':

            self.turn_ticks += 1

            # Ruota sul posto

            cmd.angular.z = 0.5 * self.turn_direction

            # Almeno 1,5 secondi di rotazione, poi riprende ad avanzare
            # quando davanti è libero

            # Questo if impedisce al robot di interrompere immediatamente una rotazione
            # Quando sono trascorsi più di 15 cicli (1,5 secondi) ed ho 85 cm liberi, torno
            # in modalità FORWARD
            
            if (
                self.turn_ticks >= 15
                and self.front_distance > self.clear_distance
            ):
                self.state = 'FORWARD'
                self.get_logger().info('Percorso libero: riprendo ad avanzare')

        self.publisher.publish(cmd)

def main(args = None):
    rclpy.init(args=args)
    node = ObstacleAvoidance()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:

        # Ferma il robot quando chiudiamo il nodo
        node.publisher.publish(Twist())
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()

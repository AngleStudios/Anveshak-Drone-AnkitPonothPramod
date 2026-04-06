import rclpy
from rclpy.node import Node
import random as rand

from std_msgs.msg import Float32 # creates a number that uses 32 bits of storage


class AltitudePublisher(Node):

    def __init__(self):
        super().__init__('altitude_publisher')
        self.publisher_ = self.create_publisher(Float32, 'altitude', 1) # a short queue size of 1 is recommended for drone systems since we only want the latest data
        timer_period = 1  # since the data is sent at a rate of 1Hz
        self.timer = self.create_timer(timer_period, self.timer_callback)
        self.altitude = 0.0

    def timer_callback(self):
        msg = Float32()
        msg.data = float(self.altitude)
        self.publisher_.publish(msg)
        self.get_logger().info('Publishing: %fm' % msg.data)
        self.altitude += rand.random()*10 # simulate climbing a random distance from 0 to 10 meters per second


def main(args=None):
    rclpy.init(args=args)

    altitude_publisher = AltitudePublisher()

    rclpy.spin(altitude_publisher)

    # Destroy the node explicitly
    # (optional - otherwise it will be done automatically
    # when the garbage collector destroys the node object)
    altitude_publisher.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
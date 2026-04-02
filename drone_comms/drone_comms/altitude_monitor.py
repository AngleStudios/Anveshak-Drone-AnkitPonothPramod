import rclpy
from rclpy.node import Node

from std_msgs.msg import Float32
THRESHOLD = 100.0 # 100 meters is the max height for threshold here


class AltitudeSubscriber(Node):

    def __init__(self):
        super().__init__('altitude_subscriber')
        self.subscription = self.create_subscription(
            Float32,
            'altitude',
            self.listener_callback,
            1)
        self.subscription  # prevent unused variable warning

    def listener_callback(self, msg):
        self.altitude = msg.data
        if(self.altitude<=THRESHOLD):
            self.get_logger().info('Current drone altitude: %fm' % self.altitude)
        else:
            self.get_logger().warn('Current drone altitude: %fm' % self.altitude)


def main(args=None):
    rclpy.init(args=args)

    altitude_subscriber = AltitudeSubscriber()

    rclpy.spin(altitude_subscriber)

    # Destroy the node explicitly
    # (optional - otherwise it will be done automatically
    # when the garbage collector destroys the node object)
    altitude_subscriber.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
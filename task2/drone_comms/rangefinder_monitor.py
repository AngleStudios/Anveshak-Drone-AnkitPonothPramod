import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped
from rclpy.qos import qos_profile_sensor_data

WARN_THRESHOLD = 1.0  # metres -- warn if closer than this to the ground


class RangefinderMonitor(Node):
    def __init__(self):
        super().__init__('rangefinder_monitor')

        self.sub = self.create_subscription(
            PoseStamped,
            '/mavros/local_position/pose',
            self.position_finder,
            qos_profile_sensor_data
        )

        # Throttle log output to 1 Hz with a timer
        self._last_range = None
        self.create_timer(1.0, self.report)

    def position_finder(self, msg):
        self._last_range = msg.pose.position.z

    def report(self):
        if self._last_range is None:
            self.get_logger().info('Waiting for rangefinder data...')
            return

        r = self._last_range

        if r < WARN_THRESHOLD:
            self.get_logger().warn(f'CLOSE TO GROUND: {r:.2f} m')
        else:
            self.get_logger().info(f'Altitude AGL: {r:.2f} m')


def main():
    rclpy.init()
    rclpy.spin(RangefinderMonitor())
    rclpy.shutdown()

if __name__ == '__main__':
    main()
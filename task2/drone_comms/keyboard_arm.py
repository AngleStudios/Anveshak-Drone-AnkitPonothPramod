import rclpy
from rclpy.node import Node
from mavros_msgs.srv import CommandBool, SetMode
import sys
import tty
import termios

class KeyboardArm(Node):
    def __init__(self):
        super().__init__('keyboard_arm')
        # Fixed service strings: removed spaces and used standard quotes
        self.arm_cli = self.create_client(CommandBool, '/mavros/cmd/arming')
        self.mode_cli = self.create_client(SetMode, '/mavros/set_mode')
        
        # Wait for services to be available so the script doesn't crash on start
        while not self.arm_cli.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('Waiting for arming service...')
        
        # Switch to GUIDED on startup
        self._set_mode('GUIDED')
        self.get_logger().info('Ready -- press A to arm | D to disarm | Q to quit')

    def _call(self, client, req):
        future = client.call_async(req)
        rclpy.spin_until_future_complete(self, future)
        return future.result()

    def _set_mode(self, mode):
        req = SetMode.Request()
        req.custom_mode = mode
        return self._call(self.mode_cli, req)

    def arm(self, value: bool):
        req = CommandBool.Request()
        req.value = value
        result = self._call(self.arm_cli, req)
        
        state = 'ARMED' if value else 'DISARMED'
        if result and result.success:
            self.get_logger().info(f'Drone {state}')
        else:
            self.get_logger().warn(f'Failed to {state.lower()} -- check pre-arm conditions')

def get_key():
    """Read a single keypress without waiting for Enter."""
    fd = sys.stdin.fileno()
    old = termios.tcgetattr(fd)
    try:
        tty.setraw(fd)
        return sys.stdin.read(1)
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old)

def main():
    rclpy.init()
    node = KeyboardArm()
    try:
        # Simple loop to capture keys
        while rclpy.ok():
            key = get_key().lower()
            if key == 'a':
                node.arm(True)
            elif key == 'd':
                node.arm(False)
            elif key == 'q':
                break
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
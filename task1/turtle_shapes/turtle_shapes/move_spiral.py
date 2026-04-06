import rclpy
from rclpy.node import Node
import math
from geometry_msgs.msg import Twist
from enum import Enum, auto

SPEED = 2 # velocity of spiral
SMOOTHNESS = 100 # how smooth the curve looks
RINITIAL = 0.5 # r0 value. note: do not put 0 as initial value of theta might become infinity
KVALUE = 0.2 # value of k in the equation (r = r0 + k*theta)

class Current_Move(Enum):
    MOVE = auto()
    ROTATE = auto()
    FINISHED = auto()


class spiral_move(Node):
    def __init__(self):
        # create everything necessary for initialization
        super().__init__('spiral_move') # create the node
        self.publisher_ = self.create_publisher(Twist, '/turtle1/cmd_vel', 1) # create the publisher for the node
        self.timer = self.create_timer(1/SMOOTHNESS, self.spiral_turtle) # this function will now run move_turtle every 1 second
        self.get_logger().info("Spiral Mover has started!")
        self.r = RINITIAL
        self.theta = 0
        self.prev_angular_vel = SPEED/self.r

    def spiral_turtle(self):
        # the main code that runs every 1 second
        vel_msg = Twist() # we will create a twist variable that we can publish to our channel
        vel_msg.linear.x = float(SPEED) # at the start, we only want it to move forward
        vel_msg.linear.y = 0.0
        vel_msg.linear.z = 0.0
        vel_msg.angular.x = 0.0
        vel_msg.angular.y = 0.0
        vel_msg.angular.z = float(SPEED/self.r) # we will give it the stored z angular velocity
        
        prev_av = self.prev_angular_vel
        self.theta += prev_av*1/SMOOTHNESS
        self.prev_angular_vel = SPEED/self.r
        self.r = RINITIAL + KVALUE*self.theta

        if(self.theta>3*(2*math.pi)):
            self.get_logger().info("Spiral has been made. Task Completed.")
            self.timer.destroy()
            self.publisher_.publish(Twist())
            return
            
        self.publisher_.publish(vel_msg)

def main(args = None):
    rclpy.init(args=args) # call rclpy and initialise it
    node = spiral_move() # make a node with the previously defined class
    rclpy.spin(node) # loop the node and try running it

    # when the code ir shut off, run the following
    node.destroy_node() # destroy the node
    rclpy.shutdown() # shutdown rclpy

if __name__ == '__main__':
    main()
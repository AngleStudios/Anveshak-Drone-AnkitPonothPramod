import rclpy
from rclpy.node import Node
import math
from geometry_msgs.msg import Twist
from enum import Enum, auto

PRECISION = 2.0
LENGTH = 2.5
NUMBER_OF_TURNS = 4

class Current_Move(Enum):
    MOVE = auto()
    ROTATE = auto()
    FINISHED = auto()


class diamond_move(Node):
    def __init__(self):
        # create everything necessary for initialization
        super().__init__('diamond_move') # create the node
        self.publisher_ = self.create_publisher(Twist, '/turtle1/cmd_vel', 1) # create the publisher for the node
        self.timer = self.create_timer(1/PRECISION, self.move_turtle) # this function will now run move_turtle every 1 second
        self.current_move = Current_Move['MOVE']
        self.get_logger().info("Diamond Mover has started!")
        self.turns = 0

    def move_turtle(self):
        if(self.turns>=NUMBER_OF_TURNS):
            self.current_move=Current_Move['FINISHED']
            self.stop_turtle()
            return
        
        # the main code that runs every 1 second
        vel_msg = Twist() # we will create a twist variable that we can publish to our channel
        vel_msg.linear.x = float(LENGTH*PRECISION) # at the start, we only want it to move forward
        vel_msg.linear.y = 0.0
        vel_msg.linear.z = 0.0
        vel_msg.angular.x = 0.0
        vel_msg.angular.y = 0.0
        vel_msg.angular.z = 0.0 # we will give it no angular rotation either

        if(self.current_move==Current_Move['FINISHED']):
            vel_msg.linear.x = 0.0
            vel_msg.angular.z = 0.0
        elif(self.current_move==Current_Move['ROTATE']):
            vel_msg.linear.x = 0.0
            vel_msg.angular.z = (math.pi/2)*PRECISION
            self.current_move=Current_Move['MOVE']
            self.turns += 1
        else:
            self.current_move = Current_Move['ROTATE']
            
        
        self.publisher_.publish(vel_msg)

    def stop_turtle(self):
        self.publisher_.publish(Twist())
        self.get_logger().info("Diamond has been made. Task Completed.")
        self.timer.destroy()

def main(args = None):
    rclpy.init(args=args) # call rclpy and initialise it
    node = diamond_move() # make a node with the previously defined class
    rclpy.spin(node) # loop the node and try running it

    # when the code ir shut off, run the following
    node.destroy_node() # destroy the node
    rclpy.shutdown() # shutdown rclpy

if __name__ == '__main__':
    main()
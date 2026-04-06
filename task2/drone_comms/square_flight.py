import rclpy
from rclpy.node import Node
import math
from rclpy.qos import qos_profile_sensor_data
from geometry_msgs.msg import PoseStamped
from mavros_msgs.srv import CommandTOL
from mavros_msgs.srv import CommandBool
from mavros_msgs.msg import State
from mavros_msgs.srv import SetMode
from enum import Enum, auto


class square_flight(Node):
    def __init__(self):
        # create everything necessary for initialization
        super().__init__('square_drone') # create the node

        self.mode_cli = self.create_client(SetMode, '/mavros/set_mode') # client to change the mode of the drone to GUIDED
        self.arm_cli = self.create_client(CommandBool, '/mavros/cmd/arming') # client to arm the drone
        self.takeoff_cli = self.create_client(CommandTOL, '/mavros/cmd/takeoff') # client to give the TAKEOFF command

        self.last_position = None # set default initial position of drone as None
        self.current_state = State() # set default current_state of drone
        self.armed_ = False # drone is not armed initially (assumed)
        self.setup_complete = False # setup = setting mode to GUIDED + Arming Drone
        self.mode_req_sent = False # has request for setting drone mode to GUIDED been sent?
        self.arm_req_sent = False # has request for arming drone been sent?

        # subscribe to the position channel of drone
        self.subscription = self.create_subscription(
            PoseStamped,              
            '/mavros/local_position/pose',           
            self.topic_callback,
            qos_profile_sensor_data
        )
        # subscribe to the state channel of drone
        self.create_subscription(
            State,
            '/mavros/state',
            self.state_callback,
            10
        )

        # all the locations that the drone will have to go through
        self.locs = [
            (0.0, 0.0, 0.0),
            (0.0, 0.0, 5.0),
            (10.0, 0.0, 5.0),
            (10.0, 10.0, 5.0),
            (0.0, 10.0, 5.0),
            (0.0, 0.0, 5.0)
        ]
        self.current_loc = 0 # the index of the current location the drone is in

        self.publisher_ = self.create_publisher(PoseStamped, '/mavros/setpoint_position/local', 10) # create the publisher for the node
        self.timer = self.create_timer(0.1, self.flight_code) # this function will now run flight_code every 0.1 second

    def flight_code(self):
        if self.current_state is State(): # if current_state is default, it will crash in the next move, so don't do anything
            print("Waiting for current state to be received...")
            return

        if not self.setup_complete:
            # First, ensure we are in GUIDED mode
            if self.current_state.mode != 'GUIDED':
                if not self.mode_req_sent:
                    req = SetMode.Request()
                    req.custom_mode = 'GUIDED'
                    self.get_logger().info("Requesting GUIDED mode...")
                    self.mode_cli.call_async(req)
                    self.mode_req_sent = True
                return

            # Next, ensure we are ARMED
            if not self.current_state.armed:
                if not self.arm_req_sent:
                    req_arm = CommandBool.Request()
                    req_arm.value = True
                    self.get_logger().info("Requesting ARM...")
                    self.arm_cli.call_async(req_arm)
                    self.arm_req_sent = True
                return

            self.get_logger().info("Drone is GUIDED and ARMED. Starting mission!")
            self.setup_complete = True
                
        if(self.last_position==None): # if drone location has not been received, it will crash, so don't continue
            return

        msg = PoseStamped()
        changeHasOccured = False # we will only print stuff if something changes

        # check if the drone is somewhat close to the desired position
        if(math.isclose(self.locs[self.current_loc][0], self.last_position.pose.position.x, abs_tol=1) 
            and math.isclose(self.locs[self.current_loc][1], self.last_position.pose.position.y, abs_tol=1) 
            and math.isclose(self.locs[self.current_loc][2], self.last_position.pose.position.z, abs_tol=1)):
            
            # if drone is on the last position, we start landing
            if(self.current_loc==len(self.locs)-1):
                self.land_seq()
                return
            
            # set location of drone to next position, so drone can start going there
            self.current_loc += 1
            changeHasOccured = True

        # takeoff command
        if(self.current_loc == 1):
            req = CommandTOL.Request()
            req.altitude = 5.0
            self.takeoff_cli.call_async(req)
            if(changeHasOccured):
                self.get_logger().info(f'Initiating Takeoff to {req.altitude}')
            return
        
        # location to move to
        msg.pose.position.x = self.locs[self.current_loc][0]
        msg.pose.position.y = self.locs[self.current_loc][1]
        msg.pose.position.z = self.locs[self.current_loc][2]

        # publish that message
        self.publisher_.publish(msg)

        # print message only if a change has occured
        if(changeHasOccured):
            self.get_logger().info(f'Moving to waypoint {self.locs[self.current_loc][0]}, {self.locs[self.current_loc][1]}, {self.locs[self.current_loc][2]})')


    # save position of the drone
    def topic_callback(self, msg):
        self.last_position = msg
    
    # save state of the drone
    def state_callback(self, msg):
        self.current_state = msg

    # land the drone
    def land_seq(self):
        req = SetMode.Request()
        req.custom_mode = 'LAND'
        self.mode_cli.call_async(req)
        self.get_logger().info('Initiating safe landing...')
        self.timer.cancel()


def main():
    rclpy.init() # call rclpy and initialise it
    node = square_flight() # make a node with the previously defined class
    rclpy.spin(node) # loop the node and try running it

    # when the code ir shut off, run the following
    node.destroy_node() # destroy the node
    rclpy.shutdown() # shutdown rclpy

if __name__ == '__main__':
    main()
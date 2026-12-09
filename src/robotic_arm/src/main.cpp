#include "rclcpp/rclcpp.hpp"
#include <memory>
#include <chrono>
#include <iostream>
#include <string>
#include "robotic_arm/main.hpp"

using namespace std::chrono_literals;

class Orchestrator : public rclcpp::Node{
  public:
    explicit Orchestrator(const std::string& name) : Node(name) {
      rclcpp::Node::SharedPtr root_pub = this->create_sub_node(ROOT_PUB);
      rclcpp::Node::SharedPtr root_sub = this->create_sub_node(ROOT_SUB);
      auto ctx = std::make_shared<rclcpp::Context>();
      rclcpp::ExecutorOptions opts;
      opts.context = ctx;
      rclcpp::executors::MultiThreadedExecutor exec(opts);
      exec.add_node(std::make_shared<rclcpp::Controller>("controller",rclcpp::NodeOptions().context(ctx)));
      exec.add_node(std::make_shared<rclcpp::Reciver>("reciever",rclcpp::NodeOptions().context(ctx)));
      ctx->shutdown("Terminated");
    }
  private:
    rclcpp::TimerBase::SharedPtr timer_;
};




int main(int argc,char ** argv){
  rclcpp::init(argc,argv);
  rclcpp::spin(std::make_shared<Orchestrator>("orchestrator"));
  rclcpp::shutdown();
  
  return 0;
}

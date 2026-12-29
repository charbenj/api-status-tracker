variable "aws_region" {
  type    = string
  default = "eu-west-2"
}

variable "app_name" {
  type    = string
  default = "api-status-tracker"
}

variable "container_port" {
  type    = number
  default = 8080
}
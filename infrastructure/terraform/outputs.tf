
output "instance_id" {
  description = "EC2 instance ID"
  value       = aws_instance.agent.id
}

output "public_ip" {
  description = "EC2 public IP address"
  value       = aws_instance.agent.public_ip
}

output "public_dns" {
  description = "EC2 public DNS"
  value       = aws_instance.agent.public_dns
}

output "ssh_command" {
  description = "SSH connection command"
  value       = "ssh -i ~/.ssh/aws-builder ubuntu@${aws_instance.agent.public_ip}"
}

output "vnc_tunnel_command" {
  description = "Secure VNC tunnel command"
  value       = "ssh -i ~/.ssh/aws-builder -N -L 5900:127.0.0.1:5900 ubuntu@${aws_instance.agent.public_ip}"
}

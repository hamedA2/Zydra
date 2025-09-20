Vagrant.configure(2) do |config|
    config.vm.box = "hashicorp/bionic64"
    config.vm.provider "virtualbox" do |vb|
      vb.cpus = 4
      vb.memory = 4096
    end
    config.vm.hostname = "Zydra"
    config.vm.synced_folder ".", "/vagrant"
    config.ssh.extra_args = ["-t", "cd /vagrant; bash --login"]
    config.ssh.forward_agent = true  
    # Ensure Python 3.13+ is available for latest Zydra.py compatibility
    config.vm.provision "shell", path: "script.sh"
end
  
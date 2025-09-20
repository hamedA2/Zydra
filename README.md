# Zydra
Zydra is a file password recovery tool and Linux shadow file cracker. 
It uses the dictionary search or Brute force method for cracking passwords.
## Supported Files
*	RAR Files
*	Legacy ZIP Files
*	PDF Files
*	Linux Shadow Files (zydra can find all the user’s password in the linux shadow file one after the other)
## Prerequisites
To run the app, minimal requirements are:
*	Python 3.3 or higher
*	debian-based linux distro, preferably Kali linux 2
*	**qpdf** and **unrar** packages<br /> Installing these packages on kali is as easy as running the following commands on terminal:
<br />```$ sudo apt-get update```
<br />```$ sudo apt-get install qpdf unrar```
*	some python modules in this program need to be installed manually, like:
zipfile, rarfile, crypt, pyfiglet, py-term(for term module) and so on.
you can use pip3 for install them
example: <br />```$ pip3 install py-term```
<br />**notice**: rar,zip and pdf files must have an extension, shadow files does not need an extension.
*   Install figlet font "epic" if it does not exist on your system:
<br/> ```sudo wget http://www.figlet.org/fonts/epic.flf -O /usr/share/figlet/epic.flf```
## Disclaimer
This tool is only for testing and academic purposes. Do not use it for illegal purposes!
## Features
*	Cracking files password using two methods:  **1.** dictionary method **2.** brute force method
*	In the brute force method, you can specify the min length and max length of the passwords.
*	 In the brute force method, you can specify the type of characters that may be used in the password.
*	There is a percent progress bar showing how much of the process has been performed.
*	Error handling.
*	One of the most important features of Zydra is the multiprocessing feature that speeds up the program. For example if you have 8 CPU cores, Zydra will use all of them for processing at the same time.
## Installation
Download Zydra by cloning the Git repository:
  <br />```$ git clone https://github.com/hamedA2/Zydra.git```
  
You can also use [vagrant](https://www.vagrantup.com/) to automatically install and run Zydra (see below for updated instructions).
## Usage
To get a list of all options and learn how to use this app, enter the following command:<br />
  <br />```$ python3 Zydra.py -h```

**Note:**
Zydra now supports Python 3.13+ and is compatible with recent changes in the Python ecosystem (e.g., crypt module deprecation). If you use Vagrant, the provisioning script will attempt to install Python 3.13 or fall back to Python 3.10 if not available. All required dependencies are installed automatically.
  <br /><br /> 	
  ![alt text](https://github.com/hamedA2/images/blob/master/help.png)
## Examples
**1- Dictionary search to find the password for a zip file**
<br />In this example I use rockyou.txt dictionary
<br /><br />```$ python3 Zydra.py –f file.zip –d rockyou.txt```<br /><br />
![alt text](https://github.com/hamedA2/images/blob/master/zip_example.png)
 
**2- Brute force search to find the password for the users in the shadow file**
<br />Minimum length of password is 4 and maximum length is 4 and we try to find passwords that are composed of numbers and symbols letters.
<br /><br />```$ python3 Zydra.py –f shadow –b digits,symbols –m 4 –x 4```<br /><br />
![alt text](https://github.com/hamedA2/images/blob/master/shadow_modified.png)

## Vagrant
To run Zydra using vagrant use the following command (you have to be in the same folder as the repository):

and once it finishes inialisation, you can run:
to connect to the virtual machine.

### Vagrant Usage (Updated for Latest Zydra)

1. Start the VM and auto-provision dependencies:
  ```
  vagrant up
  ```
2. SSH into the VM:
  ```
  vagrant ssh
  ```
3. Run Zydra (use python3.13 or python3.10 as installed):
  ```
  python3.13 Zydra.py -h
  # or
  python3.10 Zydra.py -h
  # or
  python3 Zydra.py -h
  ```
4. To exit the VM, type `exit`.
5. To destroy the VM, run `vagrant destroy`.

More information regarding vagrant usage can be found [here](https://www.vagrantup.com/docs/cli/)

**Note:**
By default the `Vagrantfile` uses the following settings:
```
   vb.cpus = 4
   vb.memory = 4096
```
Edit the `Vagrantfile` and change those values to improve the performance.

## Author

* **Hamed Hosseini** 

A special thank to, [Hamed Izadi](https://github.com/hamedeasy)
## License
This project is licensed under the MIT License - see the [LICENSE.md](https://github.com/hamedA2/Zydra/blob/master/LICENSE) file for details
 		


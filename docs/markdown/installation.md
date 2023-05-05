# Installation
For this example we're using a redpesk image with Qemu

## Booting a redpesk image with Qemu

### Launch a x86\_64 image

Documentation can be found at : https://docs.redpesk.bzh/docs/en/master/redpesk-os/boards/docs/boards/qemu.html

## Prerequisites

### OVMF

OVMF is a port of Intel’s Tianocore firmware to the qemu virtual machine.

Ubuntu

    sudo apt-get install qemu-kvm ovmf
    

Fedora

    sudo dnf install qemu-kvm edk2-ovmf
    

OpenSUSE

    sudo zypper install qemu-edk2 qemu-kvm ovmf
    

---
### Download the x86\_64 image

Create a directory to download the image:

    mkdir ~/redpeskimage
    cd ~/redpeskimage
    

Then download the latest redpesk OS image with this command:

    wget -r -nd -nc --no-parent -A "redpesk*smack*" 'https://download.redpesk.bzh/redpesk-lts/arz-1.1-update/images/smack/minimal/x86_64/generic/'
    

See [Download Images](https://docs.redpesk.bzh/docs/en/master/redpesk-os/hardware-support/docs/boards/download-images.html) section for link details.

### Control the image integrity

Before doing anything, please control the integrity of the downloaded redpesk image. Example:

    sha256sum -c redpesk*.tar.xz.sha256
    redpesk*x86_64*.tar.xz: OK
    

### Extract the image

    tar xJf redpesk*.tar.xz
    
---
### Launch the Qemu

    PORT_SSH=3333
    # For Ubuntu
    OVMF="/usr/share/qemu/OVMF.fd"
    # Uncomment/change for Fedora
    #OVMF="/usr/share/OVMF/OVMF_CODE.fd"
    
    ~/redpeskimage$ qemu-system-x86_64 \
        -hda "Redpesk-OS.img" \
        -enable-kvm -m 2048 \
        -cpu kvm64 \
        -cpu qemu64,+ssse3,+sse4.1,+sse4.2,+popcnt \
        -smp 4 \
        -vga virtio \
        -device virtio-rng-pci \
        -serial mon:stdio \
        -serial null \
        -soundhw hda \
        -net nic \
        -net user,hostfwd=tcp::$PORT_SSH-:22 \
        -bios $OVMF
    

Wait! It is booting…

### Connect to the qemu over SSH

    ssh -p $PORT_SSH root@localhost
    

> _NOTE: Default root password is: `root`._

### Download the RPM application :

(*at the moment and for this example, it is helloworld-python-binding-0.0.0+20230515+110515+0+gee46976-0.helloworld.python.binding_300fc02b.rparz_1.3.x86_64.rpm*)

    [root@localhost ~] wget --no-check-certificate https://distro-app-next.lorient.iot/kbuild/work/tasks/4244/114244/helloworld-python-binding-0.0.0+20230515+110515+0+gee46976-0.helloworld.python.binding_300fc02b.rparz_1.3.x86_64.rpm

### And run the installation of the RPM

    [root@localhost ~]# dnf install helloworld-python-binding-0.0.0+20230515+110515+0+gee46976-0.helloworld.python.binding_300fc02b.rparz_1.3.x86_64.rpm
    

### Check your RPM files
```
[root@localhost ~] rpm -ql helloworld-python-binding
/etc/redpesk/helloworld-python-binding
/usr/lib/python3.6/site-packages/helloworld_python_binding
/usr/lib/python3.6/site-packages/helloworld_python_binding-1.0.0-py3.6.egg-info
/usr/lib/python3.6/site-packages/helloworld_python_binding-1.0.0-py3.6.egg-info/PKG-INFO
/usr/lib/python3.6/site-packages/helloworld_python_binding-1.0.0-py3.6.egg-info/SOURCES.txt
/usr/lib/python3.6/site-packages/helloworld_python_binding-1.0.0-py3.6.egg-info/dependency_links.txt
/usr/lib/python3.6/site-packages/helloworld_python_binding-1.0.0-py3.6.egg-info/not-zip-safe
/usr/lib/python3.6/site-packages/helloworld_python_binding-1.0.0-py3.6.egg-info/requires.txt
/usr/lib/python3.6/site-packages/helloworld_python_binding-1.0.0-py3.6.egg-info/top_level.txt
/usr/lib/python3.6/site-packages/helloworld_python_binding/__init__.py
/usr/lib/python3.6/site-packages/helloworld_python_binding/__pycache__
/usr/lib/python3.6/site-packages/helloworld_python_binding/__pycache__/__init__.cpython-36.opt-1.pyc
/usr/lib/python3.6/site-packages/helloworld_python_binding/__pycache__/__init__.cpython-36.pyc
/usr/lib/python3.6/site-packages/helloworld_python_binding/__pycache__/helloworld-binding.cpython-36.opt-1.pyc
/usr/lib/python3.6/site-packages/helloworld_python_binding/__pycache__/helloworld-binding.cpython-36.pyc
/usr/lib/python3.6/site-packages/helloworld_python_binding/helloworld-binding.py
/usr/share/doc/helloworld-python-binding
/usr/share/doc/helloworld-python-binding/README.md
/usr/share/licenses/helloworld-python-binding
/usr/share/licenses/helloworld-python-binding/LICENSE
```
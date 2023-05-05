# helloworld-python-binding

<img src="docs/images/logo_fish+redpesk.svg" height="100">
<img src="docs/images/logo_python.svg" height="100">

A python version of helloworld-binding example, implemented in a redpesk context



## Pre-requisites

To follow this tutorial without inconvenience, you have to get the following tools ready to use:

- wget

- tar

- ssh

- qemu (more details at a later stage)

Moreover, in order to use redpesk services, you must register [here](https://community-app.redpesk.bzh/signup) ! You can either use a GitHub or a GitLab account.

## Build

The aim of this part is to create a package which contained the helloworld-python-binding application.

### Specfile

In order to correctly build an RPM package in the redpesk context, your project should contain a specfile.  
The helloworld-python-binding specfile can be found at the following path:
[conf.d/packaging/helloworld-python-binding.spec](conf.d/packaging/helloworld-python-binding.spec).  
This specfile will be used by redpesk to describe how to build your helloworld binding application. The resulting build produces an helloworld widget that is embedded in a RPM.  
Please read the [documentation](https://docs.redpesk.bzh/) to correctly create and set your redpesk project and application set up.

## Deploy on a board

Now that an helloworld-python-binding package have been generated thanks to redpesk, let's see how to install it on a board.  
Since redpesk support cross-compilation, we can use either a x86_64 or aarch64 board to get your package installed in.  
During this part, one case will be studied:

- Emulated x86_64 board: **qemu-x86_64**

If you want to use the helloworld-python-binding in an embedded aarch64 context, but do not have a real board, an other tutorial is present at the following [path](https://docs.redpesk.bzh/docs/en/master/redpesk-os/boards/docs/boards/qemu.html#launch-a-aarch64-image).

## Booting a redpesk image with Qemu

Launch a x86\_64 image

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

---

### Connect to the qemu over SSH

You can access your emulated board with the following command:

    ssh -p $PORT_SSH root@localhost
    

> _NOTE: Default root password is: `root`._

## Installing your package

Once you get in your redpesk image, you can proceed to the package download and installation.

### Download the RPM application :

(*at the moment and for this example, it is helloworld-python-binding-0.0.0+20230515+110515+0+gee46976-0.helloworld.python.binding_300fc02b.rparz_1.3.x86_64.rpm*)

    [root@localhost ~] wget --no-check-certificate https://distro-app-next.lorient.iot/kbuild/work/tasks/4244/114244/helloworld-python-binding-0.0.0+20230515+110515+0+gee46976-0.helloworld.python.binding_300fc02b.rparz_1.3.x86_64.rpm

### And run the installation of the application

    [root@localhost ~] dnf install helloworld-python-binding-0.0.0+20230515+110515+0+gee46976-0.helloworld.python.binding_300fc02b.rparz_1.3.x86_64.rpm
    

---

## Run the binding
```js
[root@localhost ~] python3.6 /usr/lib/python3.6/site-packages/helloworld_python_binding/helloworld-binding.py
Entering Python module initialization function PyInit__afbpyglue
   NOTICE: Entering binder mainloop
   NOTICE: loopBinderCb=helloworld-python
```
---

## Use the binding with Command Line
### PING Test
In another terminal, via ssh, you can access to its verb **ping** which belong to its api **helloworld** thanks to a HTTP or websocket request sent to the port `1234` such as follow

> _tip: for a better display of the request response, install jq with: `dnf install jq` and use it with `| jq` like in the following command_

```
  [root@localhost ~] curl -H "Content-Type: application/json" http://localhost:1234/api/helloworld/ping | jq
```

You should get the following answer from the request

```bash
  % Total    % Received % Xferd  Average Speed   Time    Time     Time  Current
                                 Dload  Upload   Total   Spent    Left  Speed
100    83  100       83 0     0  41500      0 --:--:-- --:--:-- --:--:-- 41500
{
  "jtype": "afb-reply",
  "request": {
    "status": "success",
    "code": 0
  },
  "response": {
    "pong": 1
  }
}
```

### Arguments Test {"cezam" : "open"}

```bash
[root@localhost ~] curl -H "Content-Type: application/json" http://localhost:1234/api/helloworld/testargs -d '{"cezam" : "open"}' | jq
  % Total    % Received % Xferd  Average Speed   Time    Time     Time  Current
                                 Dload  Upload   Total   Spent    Left  Speed
100   109  100    91  100    18  45500   9000 --:--:-- --:--:-- --:--:-- 54500
{
  "jtype": "afb-reply",
  "request": {
    "status": "success",
    "code": 0
  },
  "response": {
    "code": 123456789
  }
}
```
---
## Use the binding with Web UI interface & our Binder Devtool
In another terminal, set the port forwarding with ssh

    ssh -L 1234:localhost:1234 root@localhost
    
Then with your favorite web browser, access the Web UI with this url :

    localhost:1234/devtools

![](docs/images/binder_devtools.gif)
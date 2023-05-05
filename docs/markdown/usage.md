# Usage with CLI or Web Ui

## Connect to the Qemu over SSH

    PORT_SSH=3333
    ssh -p $PORT_SSH root@localhost

> _NOTE: Default root password is `root`._
## Run the binding
```js
[root@localhost ~] python3.6 /usr/lib/python3.6/site-packages/helloworld_python_binding/helloworld-binding.py
Entering Python module initialization function PyInit__afbpyglue
   NOTICE: Entering binder mainloop
   NOTICE: loopBinderCb=helloworld-python
   NOTICE: [REQ/API helloworld] TODO : implement testargs function
```
---

## Use the binding with Command Line
In another terminal.

> _tip: for a better display of the request response, install jq with: `dnf install jq` and use it with `| jq` like in the following command_

### PING Test

```bash
  [root@localhost ~] curl -H "Content-Type: application/json" http://localhost:1234/api/helloworld/ping | jq
  % Total    % Received % Xferd  Average Speed   Time    Time     Time  Current
                                 Dload  Upload   Total   Spent    Left  Speed
100    83  100    83    0     0  41500      0 --:--:-- --:--:-- --:--:-- 41500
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

![](../images/binder_devtools.gif)
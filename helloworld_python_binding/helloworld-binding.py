#!/usr/bin/python3

"""
Copyright (C) 2020 - 2025 "IoT.bzh"
Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at
  http://www.apache.org/licenses/LICENSE-2.0
Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.
"""


import libafb

# static variables
count = 0


# ping/pong test func
def ping_cb(rqt, *args):
    global count
    count += 1
    return (0, {"pong": count})  # implicit response


def test_args_simple_cb(rqt, *args):
    libafb.notice(rqt, "testargs function")

    # Check if args = {"cezam" : "open"}
    if "cezam" not in args[0]:
        libafb.reply(rqt, -1, "Error: key cezam not found in %s", args[0])
        return
    elif type(args[0]["cezam"]) != type(str()):
        libafb.reply(rqt, -2, "Error: key cezam not a string")
        return
    elif args[0]["cezam"] == "open":
        return (0, {"code": 123456789})
    else:
        libafb.reply(
            rqt,
            -3,
            "Error: Value of cezam (%s) is not the expected one.",
            args[0]["cezam"],
        )


# executed when binder is ready to serv
def loop_binder_cb(binder, nohandle):
    libafb.notice(binder, "loop_binder_cb=%s", libafb.config(binder, "uid"))
    return 0  # keep running for ever


# api verb list
helloworld_verbs = [
    {"uid": "py-ping", "verb": "ping", "callback": ping_cb, "info": "sends ping"},
    {
        "uid": "py-args",
        "verb": "testargs",
        "callback": test_args_simple_cb,
        "info": "Test arguments",
        "sample": [{"foo": "bar"}, {"cezam": "tada"}, {"cezam": "open"}],
    },
]

# define and instantiate API
helloworld_api = {
    "uid": "helloworld-api",
    "api": "helloworld",
    "class": "test",
    "info": "A simple helloworld python binding API",
    "verbose": 9,
    "export": "public",
    "verbs": helloworld_verbs,
    "alias": ["/devtools:/usr/share/afb-ui-devtools/binder"],
}

# define and instantiate libafb-binder
helloworld_opts = {
    "uid": "helloworld-python",
    "port": 1234,
    "verbose": 9,
    "rootdir": ".",
}

# instantiate binder and API
binder = libafb.binder(helloworld_opts)
helloworldAPI = libafb.apiadd(helloworld_api)

# enter loopstart
status = libafb.loopstart(binder, loop_binder_cb)
if status < 0:
    libafb.error(binder, "Error during binder main loop execution!")
else:
    libafb.notice(binder, "Binder main loop successfully exited.")

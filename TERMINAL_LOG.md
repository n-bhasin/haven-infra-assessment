# TERMINAL_LOG — B0

## Before fixes

### `kubectl -n haven get pods`

```
NAME                         READY   STATUS             RESTARTS      AGE
photo-api-79bbb4455c-bqm8v   0/1     CrashLoopBackOff   5 (78s ago)   6m18s
```

### `kubectl -n haven describe pod -l app=photo-api`

```
Name:             photo-api-79bbb4455c-bqm8v
Namespace:        haven
Priority:         0
Service Account:  photo-api
Node:             haven-control-plane/172.24.0.2
Start Time:       Sun, 06 Dec 2026 08:40:11 +0530
Labels:           app=photo-api
                  pod-template-hash=79bbb4455c
Annotations:      <none>
Status:           Running
IP:               10.244.0.6
IPs:
  IP:           10.244.0.6
Controlled By:  ReplicaSet/photo-api-79bbb4455c
Containers:
  photo-api:
    Container ID:   containerd://15f915d16d76317ab74423b2dfc0e1ecec1be4a470beb53d6d7755c18498d64d
    Image:          haven/photo-api:dev
    Image ID:       docker.io/library/import-2026-12-06@sha256:612cacd2c659b9e1e3c91fa39963d92e5593acbe4b8591e958b61b0b1faae192
    Port:           8080/TCP
    Host Port:      0/TCP
    State:          Waiting
      Reason:       CrashLoopBackOff
    Last State:     Terminated
      Reason:       Error
      Exit Code:    137
      Started:      Sun, 06 Dec 2026 08:44:22 +0530
      Finished:     Sun, 06 Dec 2026 08:45:11 +0530
    Ready:          False
    Restart Count:  5
    Liveness:       http-get http://:8080/health delay=5s timeout=1s period=5s #success=1 #failure=3
    Readiness:      http-get http://:8080/health delay=0s timeout=1s period=5s #success=1 #failure=3
    Environment:    <none>
    Mounts:
      /var/run/secrets/kubernetes.io/serviceaccount from kube-api-access-r7hpl (ro)
Conditions:
  Type                        Status
  PodReadyToStartContainers   True 
  Initialized                 True 
  Ready                       False 
  ContainersReady             False 
  PodScheduled                True 
Volumes:
  kube-api-access-r7hpl:
    Type:                    Projected (a volume that contains injected data from multiple sources)
    TokenExpirationSeconds:  3607
    ConfigMapName:           kube-root-ca.crt
    ConfigMapOptional:       <nil>
    DownwardAPI:             true
QoS Class:                   BestEffort
Node-Selectors:              <none>
Tolerations:                 node.kubernetes.io/not-ready:NoExecute op=Exists for 300s
                             node.kubernetes.io/unreachable:NoExecute op=Exists for 300s
Events:
  Type     Reason     Age                    From               Message
  ----     ------     ----                   ----               -------
  Normal   Scheduled  6m19s                  default-scheduler  Successfully assigned haven/photo-api-79bbb4455c-bqm8v to haven-control-plane
  Warning  Unhealthy  5m28s (x3 over 6m18s)  kubelet            Readiness probe failed: Get "http://10.244.0.6:8080/health": dial tcp 10.244.0.6:8080: connect: connection refused
  Warning  Unhealthy  5m9s (x6 over 6m9s)    kubelet            Liveness probe failed: HTTP probe failed with statuscode: 404
  Warning  Unhealthy  5m4s (x16 over 6m17s)  kubelet            Readiness probe failed: HTTP probe failed with statuscode: 404
  Normal   Pulled     2m9s (x6 over 6m18s)   kubelet            Container image "haven/photo-api:dev" already present on machine and can be accessed by the pod
  Normal   Created    2m9s (x6 over 6m18s)   kubelet            Container created
  Normal   Started    2m8s (x6 over 6m18s)   kubelet            Container started
  Normal   Killing    109s (x6 over 5m59s)   kubelet            Container photo-api failed liveness probe, will be restarted
  Warning  BackOff    78s (x2 over 79s)      kubelet            Back-off restarting failed container photo-api in pod photo-api-79bbb4455c-bqm8v_haven(87801f3f-cebd-4162-8d3c-d03a6e1714fc)
```

### `kubectl -n haven logs deploy/photo-api --previous --tail=30`

```
config load failed: HTTP 403 from the Kubernetes API: {"kind":"Status","apiVersion":"v1","metadata":{},"status":"Failure","message":"configmaps \"haven-config\" is forbidden: User \"system:serviceaccount:haven:photo-api\" cannot get resource \"configmaps\" in API group \"\" in the namespace \"haven\"","reason":"Forbidden","details":{"name":"haven-config","kind":"configmaps"},"code":403}

10.244.0.1 "GET /health HTTP/1.1" 404 -
10.244.0.1 "GET /health HTTP/1.1" 404 -
config load failed: HTTP 403 from the Kubernetes API: {"kind":"Status","apiVersion":"v1","metadata":{},"status":"Failure","message":"configmaps \"haven-config\" is forbidden: User \"system:serviceaccount:haven:photo-api\" cannot get resource \"configmaps\" in API group \"\" in the namespace \"haven\"","reason":"Forbidden","details":{"name":"haven-config","kind":"configmaps"},"code":403}

10.244.0.1 "GET /health HTTP/1.1" 404 -
10.244.0.1 "GET /health HTTP/1.1" 404 -
config load failed: HTTP 403 from the Kubernetes API: {"kind":"Status","apiVersion":"v1","metadata":{},"status":"Failure","message":"configmaps \"haven-config\" is forbidden: User \"system:serviceaccount:haven:photo-api\" cannot get resource \"configmaps\" in API group \"\" in the namespace \"haven\"","reason":"Forbidden","details":{"name":"haven-config","kind":"configmaps"},"code":403}

10.244.0.1 "GET /health HTTP/1.1" 404 -
10.244.0.1 "GET /health HTTP/1.1" 404 -
config load failed: HTTP 403 from the Kubernetes API: {"kind":"Status","apiVersion":"v1","metadata":{},"status":"Failure","message":"configmaps \"haven-config\" is forbidden: User \"system:serviceaccount:haven:photo-api\" cannot get resource \"configmaps\" in API group \"\" in the namespace \"haven\"","reason":"Forbidden","details":{"name":"haven-config","kind":"configmaps"},"code":403}

10.244.0.1 "GET /health HTTP/1.1" 404 -
config load failed: HTTP 403 from the Kubernetes API: {"kind":"Status","apiVersion":"v1","metadata":{},"status":"Failure","message":"configmaps \"haven-config\" is forbidden: User \"system:serviceaccount:haven:photo-api\" cannot get resource \"configmaps\" in API group \"\" in the namespace \"haven\"","reason":"Forbidden","details":{"name":"haven-config","kind":"configmaps"},"code":403}

10.244.0.1 "GET /health HTTP/1.1" 404 -
config load failed: HTTP 403 from the Kubernetes API: {"kind":"Status","apiVersion":"v1","metadata":{},"status":"Failure","message":"configmaps \"haven-config\" is forbidden: User \"system:serviceaccount:haven:photo-api\" cannot get resource \"configmaps\" in API group \"\" in the namespace \"haven\"","reason":"Forbidden","details":{"name":"haven-config","kind":"configmaps"},"code":403}

10.244.0.1 "GET /health HTTP/1.1" 404 -
config load failed: HTTP 403 from the Kubernetes API: {"kind":"Status","apiVersion":"v1","metadata":{},"status":"Failure","message":"configmaps \"haven-config\" is forbidden: User \"system:serviceaccount:haven:photo-api\" cannot get resource \"configmaps\" in API group \"\" in the namespace \"haven\"","reason":"Forbidden","details":{"name":"haven-config","kind":"configmaps"},"code":403}

10.244.0.1 "GET /health HTTP/1.1" 404 -
config load failed: HTTP 403 from the Kubernetes API: {"kind":"Status","apiVersion":"v1","metadata":{},"status":"Failure","message":"configmaps \"haven-config\" is forbidden: User \"system:serviceaccount:haven:photo-api\" cannot get resource \"configmaps\" in API group \"\" in the namespace \"haven\"","reason":"Forbidden","details":{"name":"haven-config","kind":"configmaps"},"code":403}

10.244.0.1 "GET /health HTTP/1.1" 404 -
config load failed: HTTP 403 from the Kubernetes API: {"kind":"Status","apiVersion":"v1","metadata":{},"status":"Failure","message":"configmaps \"haven-config\" is forbidden: User \"system:serviceaccount:haven:photo-api\" cannot get resource \"configmaps\" in API group \"\" in the namespace \"haven\"","reason":"Forbidden","details":{"name":"haven-config","kind":"configmaps"},"code":403}

10.244.0.1 "GET /health HTTP/1.1" 404 -
```

### `kubectl -n haven describe svc photo-api`

```
Warning: v1 Endpoints is deprecated in v1.33+; use discovery.k8s.io/v1 EndpointSlice
Name:              photo-api
Namespace:         haven
Labels:            <none>
Annotations:       <none>
Selector:          app=photo-api
Type:              ClusterIP
IP Family Policy:  SingleStack
IP Families:       IPv4
IP:                10.96.146.241
IPs:               10.96.146.241
Port:              <unset>  80/TCP
TargetPort:        8081/TCP
Endpoints:         
Session Affinity:  None
Events:            <none>
```

## After fixes

### `kubectl -n haven get pods`

```
NAME                         READY   STATUS    RESTARTS   AGE
photo-api-55fcf8c694-nbq57   1/1     Running   0          9m13s
```

### `kubectl -n haven describe pod -l app=photo-api`

```
Name:             photo-api-55fcf8c694-nbq57
Namespace:        haven
Priority:         0
Service Account:  photo-api
Node:             haven-control-plane/172.24.0.2
Start Time:       Sun, 06 Dec 2026 08:49:36 +0530
Labels:           app=photo-api
                  pod-template-hash=55fcf8c694
Annotations:      <none>
Status:           Running
IP:               10.244.0.7
IPs:
  IP:           10.244.0.7
Controlled By:  ReplicaSet/photo-api-55fcf8c694
Containers:
  photo-api:
    Container ID:   containerd://2a53fa7e080f8f73c7361fa780cfbaac61d08fc12f3cf1f99bc7e92f109be461
    Image:          haven/photo-api:dev
    Image ID:       docker.io/library/import-2026-12-06@sha256:612cacd2c659b9e1e3c91fa39963d92e5593acbe4b8591e958b61b0b1faae192
    Port:           8080/TCP
    Host Port:      0/TCP
    State:          Running
      Started:      Sun, 06 Dec 2026 08:49:36 +0530
    Ready:          True
    Restart Count:  0
    Liveness:       http-get http://:8080/healthz delay=5s timeout=1s period=5s #success=1 #failure=3
    Readiness:      http-get http://:8080/ready delay=0s timeout=1s period=5s #success=1 #failure=3
    Environment:    <none>
    Mounts:
      /var/run/secrets/kubernetes.io/serviceaccount from kube-api-access-j5542 (ro)
Conditions:
  Type                        Status
  PodReadyToStartContainers   True 
  Initialized                 True 
  Ready                       True 
  ContainersReady             True 
  PodScheduled                True 
Volumes:
  kube-api-access-j5542:
    Type:                    Projected (a volume that contains injected data from multiple sources)
    TokenExpirationSeconds:  3607
    ConfigMapName:           kube-root-ca.crt
    ConfigMapOptional:       <nil>
    DownwardAPI:             true
QoS Class:                   BestEffort
Node-Selectors:              <none>
Tolerations:                 node.kubernetes.io/not-ready:NoExecute op=Exists for 300s
                             node.kubernetes.io/unreachable:NoExecute op=Exists for 300s
Events:
  Type     Reason     Age    From               Message
  ----     ------     ----   ----               -------
  Normal   Scheduled  9m13s  default-scheduler  Successfully assigned haven/photo-api-55fcf8c694-nbq57 to haven-control-plane
  Normal   Pulled     9m13s  kubelet            Container image "haven/photo-api:dev" already present on machine and can be accessed by the pod
  Normal   Created    9m13s  kubelet            Container created
  Normal   Started    9m13s  kubelet            Container started
  Warning  Unhealthy  9m13s  kubelet            Readiness probe failed: Get "http://10.244.0.7:8080/ready": dial tcp 10.244.0.7:8080: connect: connection refused
```

### `kubectl -n haven logs deploy/photo-api --tail=20`

```
10.244.0.1 "GET /healthz HTTP/1.1" 200 -
10.244.0.1 "GET /ready HTTP/1.1" 200 -
10.244.0.1 "GET /healthz HTTP/1.1" 200 -
10.244.0.1 "GET /ready HTTP/1.1" 200 -
10.244.0.1 "GET /healthz HTTP/1.1" 200 -
10.244.0.1 "GET /ready HTTP/1.1" 200 -
10.244.0.1 "GET /healthz HTTP/1.1" 200 -
10.244.0.1 "GET /ready HTTP/1.1" 200 -
10.244.0.1 "GET /healthz HTTP/1.1" 200 -
10.244.0.1 "GET /ready HTTP/1.1" 200 -
10.244.0.1 "GET /healthz HTTP/1.1" 200 -
10.244.0.1 "GET /ready HTTP/1.1" 200 -
10.244.0.1 "GET /healthz HTTP/1.1" 200 -
10.244.0.1 "GET /ready HTTP/1.1" 200 -
10.244.0.1 "GET /healthz HTTP/1.1" 200 -
10.244.0.1 "GET /ready HTTP/1.1" 200 -
10.244.0.1 "GET /healthz HTTP/1.1" 200 -
10.244.0.1 "GET /ready HTTP/1.1" 200 -
10.244.0.1 "GET /healthz HTTP/1.1" 200 -
10.244.0.1 "GET /ready HTTP/1.1" 200 -
```

### `kubectl -n haven describe svc photo-api`

```
Warning: v1 Endpoints is deprecated in v1.33+; use discovery.k8s.io/v1 EndpointSlice
Name:              photo-api
Namespace:         haven
Labels:            <none>
Annotations:       <none>
Selector:          app=photo-api
Type:              ClusterIP
IP Family Policy:  SingleStack
IP Families:       IPv4
IP:                10.96.146.241
IPs:               10.96.146.241
Port:              <unset>  80/TCP
TargetPort:        8080/TCP
Endpoints:         10.244.0.7:8080
Session Affinity:  None
Events:            <none>
```

### `kubectl auth can-i get configmap/haven-config -n haven --as=system:serviceaccount:haven:photo-api`

```
yes
```

_Port-forward running in the background: `kubectl -n haven port-forward svc/photo-api 18080:80`_

### `curl -sS http://localhost:18080/`

```
{"service": "photo-api", "config": {"max_upload_mb": "25", "region": "us-east-1"}}```


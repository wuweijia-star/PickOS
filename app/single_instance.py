# -*- coding: utf-8 -*-
# PickOS 班级管理系统 v6.6.0.300  ·  GPLv3  ·  Copyright (C) 2026 wuweijia-star
"""单实例运行管理与二次启动唤起"""
from PyQt6.QtNetwork import QLocalServer, QLocalSocket

class SingleInstanceManager:
    """保证只运行一个实例"""

    def __init__(self, app_name="PickOS_SingleInstance"):
        self.server_name = app_name
        self.local_server = None
        self._on_activate = None

    def try_notify_existing(self, timeout_ms=1500):
        """发送激活消息并返回"""
        socket = QLocalSocket()
        socket.connectToServer(self.server_name)
        if socket.waitForConnected(timeout_ms):
            socket.write(b"SHOW_WINDOW")
            socket.flush()
            socket.waitForBytesWritten(1000)
            try:
                socket.disconnectFromServer()
                socket.close()
            except Exception:
                pass
            return True
        try:
            socket.abort()
        except Exception:
            pass
        return False

    def start_server(self, on_activate):
        """接收其他实例的激活请求"""
        self._on_activate = on_activate
        self.local_server = QLocalServer()
        self.local_server.newConnection.connect(self._on_new_connection)

        if self.local_server.listen(self.server_name):
            return True

        
        try:
            QLocalServer.removeServer(self.server_name)
        except Exception:
            pass

        if self.local_server.listen(self.server_name):
            return True

        print(f"服务端监听失败：{self.local_server.errorString()}")
        return False

    def stop_server(self):
        """关闭服务端"""
        try:
            if self.local_server is not None:
                self.local_server.close()
                self.local_server = None
            QLocalServer.removeServer(self.server_name)
        except Exception:
            pass

    def _on_new_connection(self):
        if self.local_server is None:
            return
        conn = self.local_server.nextPendingConnection()
        if conn is None:
            return
        conn.disconnected.connect(conn.deleteLater)
        conn.readyRead.connect(lambda: self._read_message(conn))

    def _read_message(self, conn):
        try:
            data = conn.readAll()
            if b"SHOW_WINDOW" in data and self._on_activate is not None:
                self._on_activate()
        except Exception as e:
            print(f"处理激活消息失败：{e}")
        finally:
            try:
                conn.disconnectFromServer()
            except Exception:
                pass

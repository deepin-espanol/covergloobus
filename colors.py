#!/usr/bin/env python
class colors:

	colors_code = ["\033[1;37m","\033[1;36m","\033[1;33m","\033[1;31m","\033[1;m"]
	colors_name = ["white","blue","yellow","red", "reset"]
	levels_name = ["info","debug","warning","error","reset"]
	debugMode = False


	#=================== GET CODE BY COLOR ===================#
	def color(self,color):
		self.debug = debug

		for i in range(len(self.colors_name)):
			if color == self.colors_name[i]:
				return self.colors_code[i]
		return ""

	#=================== GET CODE BY LEVEL ===================#
	def level(self,level):
		for i in range(len(self.colors_name)):
			if level == self.levels_name[i]:
				return self.colors_code[i]
		return ""

	#====================== SET DEBUG =======================#
	def set_debug(self,debug):
		self.debugMode = debug

	#================= PREDEFINED MACROS =======================#
	def debug(self,string):
		if self.debugMode:
			print self.level('debug') + "[DEBUG] " + self.level('reset') + string

	def info(self,string):
		print self.level('info') + "[INFO] " + self.level('reset') + string
	
	def warning(self,string):
		print self.level('warning') + "[WARNING] " + self.level('reset') + string
	
	def error(self,string):
		print self.level('error') + "[ERROR] " + self.level('reset') + string		


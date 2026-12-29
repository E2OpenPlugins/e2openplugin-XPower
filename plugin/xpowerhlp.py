from __future__ import absolute_import
from . import _

from Screens.Screen import Screen
from Components.ActionMap import ActionMap
from Components.ScrollLabel import ScrollLabel
from Components.Button import Button
from Components.Label import Label
from Components.Pixmap import Pixmap

from . import ui
		
l1  = "\n"
l2 = "\n" * 2
l3 = "\n" * 3
s6  = " " * 6
s8  = " " * 8


class xpowerHelp(Screen):
	skin = """
	<screen position="center,center" size="800,580" resolution="1280,720" title="XPower Help" >

		<widget name="key_red" position="10,8" size="185,34" valign="center" halign="center" zPosition="4" font="Regular;20" transparent="1" />
		<eLabel position="10,44" size="185,4" backgroundColor="#00c01818" />
		<widget name="key_green" position="205,8" size="185,34" valign="center" halign="center" zPosition="4" font="Regular;20" transparent="1" />
		<eLabel position="205,44" size="185,4" backgroundColor="#00188018" />
		<widget name="key_yellow" position="400,8" size="185,34" valign="center" halign="center" zPosition="4" font="Regular;20" transparent="1" />
		<eLabel position="400,44" size="185,4" backgroundColor="#00b09000" />
		<widget name="key_blue" position="595,8" size="185,34" valign="center" halign="center" zPosition="4" font="Regular;20" transparent="1" />
		<eLabel position="595,44" size="185,4" backgroundColor="#001848c0" />

		<widget name="HelpScrollLabel" position="15,60" size="770,468" font="Regular;20" scrollbarMode="showOnDemand"/>

		<eLabel position="10,536" size="780,1" backgroundColor="#00808080" />
		<widget source="global.CurrentTime" render="Label" position="705,543" size="80,28" font="Regular;20" halign="right" valign="center" transparent="1">
			<convert type="ClockToText">Default</convert>
		</widget>
		<ePixmap pixmap="~/img/author.png" position="15,544" zPosition="2" size="25,25" scale="1" alphatest="blend" />
		<widget name="version" position="50,543" size="200,28" zPosition="2" font="Regular;18" valign="center" />
		<widget name="statusbar" position="260,543" size="435,28" font="Regular;20" valign="center" noWrap="1" />

	</screen>"""

	def __init__(self, session, plugin_path):
		self.skin_path = plugin_path
		Screen.__init__(self, session)

		self["key_red"] = Button(_("Close"))
		self["key_green"] = Button(_("All"))
		self["key_yellow"] = Button(_("Setup"))
		self["key_blue"] = Button(_("Hotkeys"))

		self["version"] = Label()
		self["statusbar"] = Label()
		self["HelpScrollLabel"] = ScrollLabel()

		self["XPowerActions"] = ActionMap(["XPowerActions"],
			{
				"cancel": self.close,
				"red": self.close,
				"green": self.whole,
				"yellow": self.setup,
				"blue": self.hotkeys,
				"ok": self.close,
				"up": self["HelpScrollLabel"].pageUp,
				"down": self["HelpScrollLabel"].pageDown,
			}, -1)

		self.setTitle(_("XPower Help"))
		self["version"].setText(_("Version") + ": %s" % (ui.version))
		self.whole()

	def hotkeys(self):
		self["HelpScrollLabel"].setText(self.hotkeysTxt())

	def setup(self):
		self["HelpScrollLabel"].setText(self.installTxt())

	def whole(self):
		self["HelpScrollLabel"].setText(self.hlpTxt() + self.hotkeysTxt() + self.installTxt())

	def hlpTxt(self):
		text  = l1 + s8 
		text += _("Welcome in plugin XPower for remote power management PC's. This plugin knows sending Magic Packet and control power status of PC.") + l1
		text += l1 + s8 
		text += _("Each operation system using its own comunication and own power managenent. There in settings of each PC item must be set true value.") + l1
		text += l1 + s8 
		text += _("If are on PC installed more OS, then create more PC's items. Priority key is name of PC.") + l1
		text += _("Dont forget, that not all mode must be supported by Your hardware!") + l2
		text += _("XPower plugin knows:") + l2 
		text += s6
		text += _("WakeUp") + l1
		text += s6
		text += _("Shutdown") + ", " + _("Reboot") + ", " + _("Abort shutdown / reboot") + l1
		text += s6
		text += _("Suspend") + ", " + _("Hibernate") + l2
		text += _("Do not forget, that Suspend and Hibernate are hardware, BIOS and drivers dependents.") + l2
		return text

	def installTxt(self):
		text =  "\t" + _("Setup") + ":" + l1
		text += _("Linux") + l2
		text += _("- install telnetd with:") + "  " + ("sudo apt-get install telnetd") + l1
		text += _("- install pm-utils with:") + "  " + ("sudo apt-get install pm-utils") + l2
		text += _("Linux (SSH)") + l2
		text += _("- install the SSH server:") + "  " + ("sudo apt install openssh-server") + l1
		text += _("- the user must be root or be allowed to use sudo") + l2
		text += _("Win10/11 (SSH)") + l2
		text += _("- in optional features add \"OpenSSH Server\"") + l1
		text += _("- set the service \"OpenSSH SSH Server\" to Automatic and run it") + l1
		text += _("- the user must be an administrator with a password (not the PIN)") + l2
		text += _("Windows 7/8") + l2
		text += _("- enable the Telnet Server") + l1
		text += _("- set Telnet server service to Automatic and run it") + l1
		text += _("- for Win8 enable ping (Firewall-Adwanced settings-Inbound Rules ... File and Printer Sharing (Echo Request - ICMPv4/6-In) to Yes") + l2
		text += _("Windows XP") + l2
		text += _("- set Telnet in Services to Automatic and run it") + l1 
		text += _("- there in Firewall add tcp port 23 for telnet") + l2
		text += _("Windows XP via net rpc") + l2
		text += _("- must be installed actual compiled \"net\" command. Problem is, that size of this file is over 8MB and some box have not enought memory for it") + l1
		text += _("- this way knows Shutdown, Reboot and Abort only!") + l3
		text += _("Note:\n telnet is easy way, but it is not safe protocol! Disable telnet port 23 on Your router, if it is possible!") + l3
		return text

	def hotkeysTxt(self):
		text = "\t" + _("Hotkeys") + ":" + l2
		text += "BouqUp\t" + _("WakeUp") + l1
		text += "BouqDown\t" + _("User defined...") + l1
		text += "1\t" + _("WakeUp") + l1
		text += "2\t" + _("Suspend") + l1
		text += "3\t" + _("Shutdown") + l1
		text += "4\t" + _("Reboot") + l1
		text += "5\t" + _("Hibernate") + l1
		text += "8\t" + _("Abort shutdown / reboot") + l1
		text += "0\t" + _("Enable/disable moving item") + l1
		text += "Menu\t" + _("Select action") + l2
		return text


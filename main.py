import discord
import os
from replit import db
from keep_alive import keep_alive

client = discord.Client()

admin = [523317757358374949, 284385395486228481]

#default color/header/headerIcon/description
#default title/footer/footerIcon
default = [0x000000, "", "", "", "Default Title", "", ""]

#https://cdn.discordapp.com/avatars/815487031538876428/f6713d1618072ba2052ae6db06e28214.png

@client.event
async def on_ready():
  print('We have logged in as {0.user}'.format(client))

@client.event
async def on_message(message):
  if message.author == client.user:
    return

  msg = message.content

#/price
#calculates dono values and outputs
  if msg.startswith("/price"):
    names = []
    prices = []
    if "gta_price" in db.keys() and db["gta_price"] != []:
      embed = discord.Embed(color = db["gta_embed"][0], description = db["gta_embed"][3])
      embed.set_author(name=db["gta_embed"][1], icon_url=db["gta_embed"][2])
      names = db["gta_name"]
      prices = db["gta_price"]
      price_list = ""
      y = []
      try:
        for (x,y) in zip(names,prices):
          price_list += "**" + x + "**: "
          price_length = 0
          price_total = 0
          for z in y:
            price_length += 1
            if z.upper() == 'N/A':
              price_length -= 1
              continue
            if '-' in z:
              price_length += 1
              p1 = z.split('-')[0]
              p2 = z.split('-')[1]
              if p2[-1].lower() == 'k':
                p2 = p2[:-1]
                p2 = str(float(p2)*1e3)
                if p1[-1].lower() != 'k' and p1[-1].lower() != 'm':
                  p1 = str(float(p1)*1e3)
              elif p2[-1].lower() == 'm':
                p2 = p2[:-1]
                p2 = str(float(p2)*1e6)
                if p1[-1].lower() != 'k' and p1[-1].lower() != 'm':
                  p1 = str(float(p1)*1e6)
              if p1[-1].lower() == 'k':
                p1 = p1[:-1]
                p1 = str(float(p1)*1e3)
              elif p1[-1].lower() == 'm':
                p1 = p1[:-1]
                p1 = str(float(p1)*1e6)
              price_total += float(p1)
              price_total += float(p2)
              continue
            if z[-1].lower() == 'k':
              z = z[:-1]
              z = str(float(z)*1e3)
            elif z[-1].lower() == 'm':
              z = z[:-1]
              z = str(float(z)*1e6)
            price_total += float(z)
          if price_length != 0:
            price_total /= price_length
            price_str = ""
            if (price_total < 1000):
              price_str = str(round(price_total,1))
            elif (price_total < 1000000):
              price_str = str(round(price_total / 1e3, 1)) + 'k'
            else:
              price_str = str(round(price_total / 1e6, 1)) + 'm'
            price_list += price_str + '\n'
          else: price_list += "N/A\n" 
      except ValueError as err:
        await message.channel.send("Error: " + str(err))
        return
      embed.add_field(name=db["gta_embed"][4], value=price_list, inline=False)
      embed.set_footer(text=db["gta_embed"][5], icon_url = db["gta_embed"][6])
      await message.channel.send(embed=embed)
      return
    await message.channel.send("Add some prices first.")  

  elif message.author.id not in admin: return

#/view
#outputs debug array
  elif msg.startswith("/view"):
    prices = []
    if "gta_name" and "gta_price" in db.keys() and db["gta_price"] != []:
      names = db["gta_name"]
      prices = db["gta_price"]
      index = 0
      for (x,y) in zip(names,prices):
        price_list = "```"
        spaces = '   '
        if index >= 10: spaces = spaces[:-1]
        if index >= 100: spaces = spaces[:-1]
        if index >= 1000: spaces = spaces[:-1]
        price_list += str(index) + ':' + spaces + '[ ' + x + ' '
        for z in y:
          price_list += z + ' '
        price_list += ']\n'
        index += 1
        await message.channel.send(price_list + "```") 
    else:
      await message.channel.send("Add some prices first.") 

#addto index val
  elif msg.startswith("/addto"):
    if len(msg.split(None,2)) <= 2:
      await message.channel.send("`/addto index p1 p2 p3 ...`")
    else:
      try:
        index = int(msg.split(None,2)[1])
        item_data = msg.split(None,2)[2].split()
        gta_data = []
        if "gta_price" in db.keys():
          gta_data = db["gta_price"]
          gta_data[index] += item_data
          db["gta_price"] = gta_data
          await message.channel.send("`Successfully added prices to " + db["gta_name"][index] + '`')
        else:
          await message.channel.send("`/addto index p1 p2 p3 ...`")
      except ValueError:
        await message.channel.send("`/addto index p1 p2 p3 ...`")
      except IndexError:
        await message.channel.send("`/addto index p1 p2 p3 ...`")
  
#/add itemname p1 p2
  elif msg.startswith("/add"):
    if len(msg.split(None,1)) <= 1 or not msg.split(None,1)[1].count(' '):
      await message.channel.send("`/add name p1 p2 p3 ...`")
      return
    item_data = msg.split(None,1)[1].split()
    gta_item = item_data.pop(0)
    gta_data = []
    if "gta_price" in db.keys():
      if "gta_name" in db.keys():
        gta_name = db["gta_name"]
        gta_name.append(gta_item)
        db["gta_name"] = gta_name
      else:
        db["gta_name"] = [gta_item]
      gta_data = db["gta_price"]
      gta_data.append(item_data)
      db["gta_price"] = gta_data
    else:
      db["gta_price"] = [item_data]
    await message.channel.send(db["gta_name"][len(db["gta_name"]) - 1] + " successfully added.")

#removefrom index val
  elif msg.startswith("/removefrom"):
    if len(msg.split(None,2)) <= 2:
      await message.channel.send("`/removefrom index value`")
    else:
      try:
        index = int(msg.split(None,2)[1])
        item_data = msg.split(None,2)[2]
        gta_data = []
        if "gta_price" in db.keys() and "gta_name" in db.keys():
          gta_name = db["gta_name"]
          gta_data = db["gta_price"]
          gta_data[index].remove(item_data)
          if gta_data[index] == []:
            popped = gta_name.pop(index)
            del gta_data[index]
            db["gta_name"] = gta_name
            db["gta_price"] = gta_data
            await message.channel.send(popped + " successfully removed.")
          else:
            db["gta_price"] = gta_data
            await message.channel.send("`Successfully removed " + item_data + " from " + gta_name[index] + '`')
      except ValueError:
        await message.channel.send("`/removefrom index value`")
      except IndexError:
        await message.channel.send("`/removefrom index value`")

#/remove itemname/index/all
  elif msg.startswith("/remove"):
    if len(msg.split(None,1)) <= 1:
      await message.channel.send("`/remove index/all`")
      return
    gta_name = []
    gta_data = []
    if "gta_name" and "gta_price" in db.keys():
      if msg.split("/remove ",1)[1] == 'all':
        db["gta_name"] = []
        db["gta_price"] = []
        await message.channel.send("Price list cleared.")
        return
      try:
        index = int(msg.split("/remove",1)[1])
      except ValueError:
        await message.channel.send("`/remove index/all`")
      gta_name = db["gta_name"]
      gta_data = db["gta_price"]
      if len(gta_name) > index and len(gta_data) > index:
        popped = gta_name.pop(index)
        del gta_data[index]
        db["gta_name"] = gta_name
        db["gta_price"] = gta_data
        await message.channel.send(popped + " successfully removed.")

#/rename index
#renames an item in the list
  elif msg.startswith("/rename"):
    if len(msg.split(None,1)) <= 1:
      await message.channel.send("`/rename index newname`")
      return
    command = msg.split("/rename ",1)[1]
    try:
      index = int(command.split(' ',1)[0])
      newname = command.split(' ',1)[1]
      gta_name = []
      if "gta_name" in db.keys():
        gta_name = db["gta_name"]
        oldname = gta_name[index]
        gta_name[index] = newname
        db["gta_name"] = gta_name
        await message.channel.send("Renamed " + oldname + " to " + newname + '.')
    except ValueError:
      await message.channel.send("`/rename index newname`")
    except IndexError:
      await message.channel.send("`/rename index newname`") 

#move oldIndex newIndex
  elif msg.startswith("/move"):
    if len(msg.split(None,2)) <= 2:
      await message.channel.send("`/move Index newIndex")
      return
    try:
      oldIndex = int(msg.split(None,2)[1])
      newIndex = int(msg.split(None,2)[2])
      names = []
      prices = []
      if "gta_name" and "gta_price" in db.keys():
        names = db["gta_name"]
        prices = db["gta_price"]
        nameMove = names.pop(oldIndex)
        priceMove = prices.pop(oldIndex)
        names.insert(newIndex, nameMove)
        prices.insert(newIndex, priceMove)
        db["gta_name"] = names
        db["gta_price"] = prices
        await message.channel.send("Moved " + names[newIndex] + " to index " + str(newIndex) + '.')
    except ValueError:
      await message.channel.send("`/move Index newIndex`")
    except IndexError:
      await message.channel.send("`/move Index newIndex`")

#embed color/header/headerIcon/description/title/footer/footerIcon/reset
  elif msg.startswith("/embed"):
    length = len(msg.split(None,2))
    if length <= 1:
      await message.channel.send("`/embed Color/Header/HeaderIcon/Description/Title/Footer/FooterIcon/Reset value`")
      return
    if "gta_embed" not in db.keys():
      db["gta_embed"] = default
    command = msg.split(None,2)[1].lower()
    if length == 2:
      if command == "color":
        hexSize = len(hex(db["gta_embed"][0])) - 2
        hexValue = "0x"
        while (hexSize < 6):
          hexValue += '0'
          hexSize = hexSize + 1
        hexValue += hex(db["gta_embed"][0])[2:]
        await message.channel.send("`Current Color: " + hexValue + '`')
      elif command == "header":
        header = db["gta_embed"][1]
        if header == "":
          header = "None"
        await message.channel.send("`Current Header: " + header + '`')
      elif command == "headericon":
        headerIcon = db["gta_embed"][2]
        if headerIcon == "":
          headerIcon = "`None`"
        await message.channel.send("`Current Header Icon:` " + headerIcon)  
      elif command == "description":
        description = db["gta_embed"][3]
        if description == "":
          description = "None"
        await message.channel.send("`Current Description: " + description + '`')
      elif command == "title":
        await message.channel.send("`Current Title: " + db["gta_embed"][4] + '`')
      elif command == "footer":
        footer = db["gta_embed"][5]
        if footer == "":
          footer = "None"
        await message.channel.send("`Current Footer: " + footer + '`')
      elif command == "footericon":
        footerIcon = db["gta_embed"][6]
        if footerIcon == "":
          footerIcon = "`None`"
        await message.channel.send("`Current Footer Icon:` " + footerIcon)
      elif command == "reset":
        await message.channel.send("`/embed reset Color/Header/HeaderIcon/Description/Title/Footer/FooterIcon/All`")
      else:
        await message.channel.send("`/embed Color/Header/HeaderIcon/Description/Title/Footer/FooterIcon/Reset value`")
    else:
      newValue = msg.split(None,2)[2]
      embed = db["gta_embed"]
      if command == "color":
        try:
          embed[0] = int(newValue, 0)
          db["gta_embed"] = embed
          hexSize = len(hex(embed[0])) - 2
          hexValue = "0x"
          while (hexSize < 6):
            hexValue += '0'
            hexSize = hexSize + 1
          hexValue += hex(embed[0])[2:]
          await message.channel.send("`New Color: " + hexValue + '`')
        except ValueError:
          await message.channel.send("`/embed Color 0x######`")
      elif command == "header":
        embed[1] = newValue
        db["gta_embed"] = embed
        await message.channel.send("`New Header: " + embed[1] + '`')
      elif command == "headericon":
        embed[2] = newValue
        db["gta_embed"] = embed
        await message.channel.send("`New Header Icon: `" + embed[2])
      elif command == "description":
        embed[3] = newValue
        db["gta_embed"] = embed
        await message.channel.send("`New Description: " + embed[3] + '`')
      elif command == "title":
        embed[4] = newValue
        db["gta_embed"] = embed
        await message.channel.send("`New Title: " + embed[4] + '`')
      elif command == "footer":
        embed[5] = newValue
        db["gta_embed"] = embed
        await message.channel.send("`New Footer: " + embed[5] + '`')
      elif command == "footericon":
        embed[6] = newValue
        db["gta_embed"] = embed
        await message.channel.send("`New Footer Icon: `" + embed[6])
      elif command == "reset":
        index = 7
        if newValue.lower() == "color":
          index = 0
        elif newValue.lower() == "header":
          index = 1
        elif newValue.lower() == "headericon":
          index = 2
        elif newValue.lower() == "description":
          index = 3
        elif newValue.lower() == "title":
          index = 4
        elif newValue.lower() == "footer":
          index = 5
        elif newValue.lower() == "footericon":
          index = 6
        elif newValue.lower() == "all":
          db["gta_embed"] = default
          await message.channel.send("`Successfully reset all embed properties to default`")
        else:
          await message.channel.send("`/embed Color/Header/HeaderIcon/Description/Title/Footer/FooterIcon/Reset Value`")
          return
        embed[index] = default[index]
        db["gta_embed"] = embed
        await message.channel.send("`Successfully reset the embed's " + newValue + '`')
      else:
        await message.channel.send("`/embed Color/Header/HeaderIcon/Description/Title/Footer/FooterIcon/Reset Value`")

#/help
#shows all commands
  elif msg.startswith("/help"):
    await message.channel.send("**Available commands:\n**```/add    & /addto\n/remove & /removefrom\n/price  & /view\n/rename & /move\n/embed  & /help```")

keep_alive()
client.run(os.getenv('TOKEN'))
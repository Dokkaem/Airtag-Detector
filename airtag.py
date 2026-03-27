import asyncio
import aiofiles
import datetime
from bleak import BleakScanner

APPLE_ID = 0x004C 
macAddress = []

async def writeFile(currentTime, fileData, tagOwned):
    async with aiofiles.open("/home/raheem/scansProgs/bleakwork/airtagScans.txt", "a", encoding="utf-8") as f:
        await f.writelines(f"{tagOwned} airtag ⎛⎝(•ⱅ•)⎠⎞ \n")
        await f.writelines(f"-" * 80 + "\n")
        await f.writelines(currentTime)
        await f.writelines(fileData)
        await f.writelines("\n")

async def run():
    print("ᕕ( ᐛ )ᕗ Scanning for AirTags... (Press Ctrl+C to stop)")

    
    #callback must accept 'device/advertisement_data'
    def detection_callback(device, adv_data):
        
        if APPLE_ID in adv_data.manufacturer_data:
            data = adv_data.manufacturer_data[APPLE_ID]
            miniData = data[3]
            status = data[2] 
            getTime = datetime.datetime.now()
            currentTime = str(getTime) 
            fileData = f": ({device.address}) | ({adv_data.rssi}) | {device.name} | Status Byte: {hex(data[2])})\n"
            
            #conditionals for printing ble data between regs and unreg airtags
            if len(data) >= 0 and data[0] == 0x12 or data[1] == 0x19:
                print(f"\n---=͟͟͞͞ =͟͟͞͞ Possible AirTag Found=͟͟͞͞ ﾍ( ´Д`)ﾉ---")
                print(f"Address: {device.address}")
                print(f"RSSI: {adv_data.rssi} dBm") 
                print(f"Raw Data: {data.hex().upper()}")
                print(f"payloadType: {data[0]}")
                print(f"payloadTypeLength: {data[1]}")
            
                if len(data) > 2 or "Unknown":
                    print(f"Status Byte: {hex(data[2])}")

                if miniData == 0x02:
                    print("Unpaired airtag")
                elif miniData == 0x03:
                    print ("registered")

                newAddress = str(device.address)
                if miniData == 0x03 and data[0] == 0x12:
                    if newAddress not in macAddress:
                        tagState = "Registered"
                        macAddress.append(str(device.address))
                        asyncio.create_task(writeFile(currentTime, fileData, tagState))         
                    else:
                        print(f"skipping {newAddress}, already scanned")
                
                if miniData == 0x02 and data[0] == 0x12:
                    if newAddress not in macAddress: 
                        tagState = "Unregistered"
                        macAddress.append(str(device.address))
                        asyncio.create_task(writeFile(currentTime, fileData, tagState))
                        
    # start scanner with detection_callback
    scanner = BleakScanner(detection_callback=detection_callback)

    async with scanner:
        # scans indefinitely
        while True:
            await asyncio.sleep(1.0)

if __name__ == "__main__":
    try:
        asyncio.run(run())
    except KeyboardInterrupt:
        print("\nStopping the hunt... (ಥ﹏ಥ)")
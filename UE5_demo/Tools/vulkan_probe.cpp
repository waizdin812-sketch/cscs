// Standalone headless probe. Bind by device UUID, verify host-visible readback.
#include <vulkan/vulkan.h>
#include <cstdio>
#include <cstring>
#include <cstdlib>
#define OK(call) do { VkResult r=(call); if(r!=VK_SUCCESS){printf("%s: %d\n",#call,r);return 1;} } while(0)
#ifdef TEST_DRAW
#include "vulkan_draw.inl"
#endif
int main(){
 setbuf(stdout,nullptr);
 VkApplicationInfo ai{VK_STRUCTURE_TYPE_APPLICATION_INFO}; ai.apiVersion=VK_API_VERSION_1_1;
 VkInstanceCreateInfo ii{VK_STRUCTURE_TYPE_INSTANCE_CREATE_INFO};ii.pApplicationInfo=&ai;
 VkInstance i;OK(vkCreateInstance(&ii,nullptr,&i));
 VkPhysicalDevice p[32],g=nullptr;uint32_t n=32;OK(vkEnumeratePhysicalDevices(i,&n,p));
 for(uint32_t j=0;j<n;j++){
  VkPhysicalDeviceIDProperties id{VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_ID_PROPERTIES};
  VkPhysicalDeviceProperties2 props{VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_PROPERTIES_2,&id};
  vkGetPhysicalDeviceProperties2(p[j],&props);
  char uuid[33];for(int k=0;k<16;k++)sprintf(uuid+2*k,"%02x",id.deviceUUID[k]);
  if(getenv("PROBE_UUID") && !strcmp(uuid,getenv("PROBE_UUID"))){g=p[j];printf("%s %s\n",props.properties.deviceName,uuid);}
 }
 if(!g)return 2;
 VkQueueFamilyProperties qs[32];n=32;vkGetPhysicalDeviceQueueFamilyProperties(g,&n,qs);
 if(!n||!(qs[0].queueFlags&VK_QUEUE_GRAPHICS_BIT))return 3;
 float priority=1;VkDeviceQueueCreateInfo qi{VK_STRUCTURE_TYPE_DEVICE_QUEUE_CREATE_INFO};
 qi.queueCount=1;qi.pQueuePriorities=&priority;
 VkDeviceCreateInfo di{VK_STRUCTURE_TYPE_DEVICE_CREATE_INFO};di.queueCreateInfoCount=1;di.pQueueCreateInfos=&qi;
 VkDevice d;OK(vkCreateDevice(g,&di,nullptr,&d));VkQueue q;vkGetDeviceQueue(d,0,0,&q);
 VkBufferCreateInfo bi{VK_STRUCTURE_TYPE_BUFFER_CREATE_INFO};bi.size=4096;bi.usage=VK_BUFFER_USAGE_TRANSFER_DST_BIT;
 VkBuffer b;OK(vkCreateBuffer(d,&bi,nullptr,&b));
 VkMemoryRequirements mr;vkGetBufferMemoryRequirements(d,b,&mr);
 VkPhysicalDeviceMemoryProperties mp;vkGetPhysicalDeviceMemoryProperties(g,&mp);
 uint32_t t=0;while(t<mp.memoryTypeCount && (!(mr.memoryTypeBits&(1u<<t))||(mp.memoryTypes[t].propertyFlags&6)!=6))t++;
 if(t==mp.memoryTypeCount)return 4;
 VkMemoryAllocateInfo ma{VK_STRUCTURE_TYPE_MEMORY_ALLOCATE_INFO,nullptr,mr.size,t};
 VkDeviceMemory mem;OK(vkAllocateMemory(d,&ma,nullptr,&mem));OK(vkBindBufferMemory(d,b,mem,0));
 VkCommandPoolCreateInfo pi{VK_STRUCTURE_TYPE_COMMAND_POOL_CREATE_INFO};VkCommandPool pool;OK(vkCreateCommandPool(d,&pi,nullptr,&pool));
 VkCommandBufferAllocateInfo ca{VK_STRUCTURE_TYPE_COMMAND_BUFFER_ALLOCATE_INFO,nullptr,pool,VK_COMMAND_BUFFER_LEVEL_PRIMARY,1};
 VkCommandBuffer cmd;OK(vkAllocateCommandBuffers(d,&ca,&cmd));
 VkCommandBufferBeginInfo cb{VK_STRUCTURE_TYPE_COMMAND_BUFFER_BEGIN_INFO};OK(vkBeginCommandBuffer(cmd,&cb));
 vkCmdFillBuffer(cmd,b,0,4096,0x13572468);
 VkMemoryBarrier mb{VK_STRUCTURE_TYPE_MEMORY_BARRIER,nullptr,VK_ACCESS_TRANSFER_WRITE_BIT,VK_ACCESS_HOST_READ_BIT};
 vkCmdPipelineBarrier(cmd,VK_PIPELINE_STAGE_TRANSFER_BIT,VK_PIPELINE_STAGE_HOST_BIT,0,1,&mb,0,nullptr,0,nullptr);
 OK(vkEndCommandBuffer(cmd));
 VkFenceCreateInfo fi{VK_STRUCTURE_TYPE_FENCE_CREATE_INFO};VkFence f;OK(vkCreateFence(d,&fi,nullptr,&f));
 VkSubmitInfo si{VK_STRUCTURE_TYPE_SUBMIT_INFO};si.commandBufferCount=1;si.pCommandBuffers=&cmd;
 puts("submit");OK(vkQueueSubmit(q,1,&si,f));OK(vkWaitForFences(d,1,&f,VK_TRUE,5000000000ULL));
 void* data;OK(vkMapMemory(d,mem,0,4096,0,&data));
 for(int k=0;k<1024;k++)if(static_cast<uint32_t*>(data)[k]!=0x13572468)return 5;
 puts("PASS 4096 bytes");vkUnmapMemory(d,mem);vkDestroyFence(d,f,nullptr);
#ifdef TEST_DRAW
 if(int result=draw(mp,d,q,pool,b,mem))return result;
#endif
 vkDestroyCommandPool(d,pool,nullptr);
 vkDestroyBuffer(d,b,nullptr);vkFreeMemory(d,mem,nullptr);vkDestroyDevice(d,nullptr);vkDestroyInstance(i,nullptr);
}

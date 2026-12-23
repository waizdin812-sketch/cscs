#include <vulkan/vulkan.h>
#include <cstdio>
#include <cstring>
#include <cstdlib>
#include <vector>
#include <fstream>
#include <functional>
#include <algorithm>
#include <cstdint>
#include <cassert>
using namespace std;
#define OK(call) do { VkResult status=(call); if(status!=VK_SUCCESS){printf("%s: %d\n",#call,status);exit(1);} } while(0)
struct Image { VkImage id; VkImageView view; VkFormat format; };
struct Buffer { VkBuffer id; void* ptr; size_t size; };
struct Camera { float x,y,z,pad,dx,dy,dz,focal,lx,ly,lz,pass; };
int main(int argc,char** argv){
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
 uint32_t family=0;
#ifdef COMPUTE
 while(family<n && (!(qs[family].queueFlags&VK_QUEUE_COMPUTE_BIT)||(qs[family].queueFlags&VK_QUEUE_GRAPHICS_BIT)))family++;
 assert(family<n);
#endif
 printf("queue family %u\n",family);
 float priority=1;VkDeviceQueueCreateInfo qi{VK_STRUCTURE_TYPE_DEVICE_QUEUE_CREATE_INFO};
 qi.queueCount=1;qi.pQueuePriorities=&priority;qi.queueFamilyIndex=family;
 VkDeviceCreateInfo di{VK_STRUCTURE_TYPE_DEVICE_CREATE_INFO};di.queueCreateInfoCount=1;di.pQueueCreateInfos=&qi;
 VkDevice d;OK(vkCreateDevice(g,&di,nullptr,&d));VkQueue q;vkGetDeviceQueue(d,family,0,&q);

 VkPhysicalDeviceMemoryProperties mp;vkGetPhysicalDeviceMemoryProperties(g,&mp);
 vector<function<void()>> release;
 auto allocate=[&](VkMemoryRequirements req,uint32_t flags){
  uint32_t t=0;
  while(t<mp.memoryTypeCount && (!(req.memoryTypeBits&(1u<<t))||(mp.memoryTypes[t].propertyFlags&flags)!=flags))t++;
  assert(t<mp.memoryTypeCount);
  VkMemoryAllocateInfo ma{VK_STRUCTURE_TYPE_MEMORY_ALLOCATE_INFO,nullptr,req.size,t};
  VkDeviceMemory mem;OK(vkAllocateMemory(d,&ma,nullptr,&mem));
  release.push_back([=]{vkFreeMemory(d,mem,nullptr);});
  return mem;
 };
 auto buffer=[&](const char* path,uint32_t usage,size_t size=0){
  ifstream file;
  if(path){file.open(path,ios::binary|ios::ate);assert(file);size=file.tellg();file.seekg(0);}
  VkBufferCreateInfo bi{VK_STRUCTURE_TYPE_BUFFER_CREATE_INFO};bi.size=size;bi.usage=usage|VK_BUFFER_USAGE_STORAGE_BUFFER_BIT;
  VkBuffer b;OK(vkCreateBuffer(d,&bi,nullptr,&b));
  VkMemoryRequirements req;vkGetBufferMemoryRequirements(d,b,&req);
  auto mem=allocate(req,VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT|VK_MEMORY_PROPERTY_HOST_COHERENT_BIT);
  OK(vkBindBufferMemory(d,b,mem,0));
  void* ptr;OK(vkMapMemory(d,mem,0,size,0,&ptr));
  if(path){file.read((char*)ptr,size);assert(file);}
  release.push_back([=]{vkUnmapMemory(d,mem);vkDestroyBuffer(d,b,nullptr);});
  return Buffer{b,ptr,size};
 };
 auto image=[&](uint32_t w,uint32_t h,VkFormat fmt,uint32_t usage,uint32_t layers=1,uint32_t levels=1){
  VkImageCreateInfo ic{VK_STRUCTURE_TYPE_IMAGE_CREATE_INFO};ic.imageType=VK_IMAGE_TYPE_2D;ic.format=fmt;
  ic.extent={w,h,1};ic.mipLevels=levels;ic.arrayLayers=layers;ic.samples=VK_SAMPLE_COUNT_1_BIT;ic.usage=usage;
  VkImage img;OK(vkCreateImage(d,&ic,nullptr,&img));
  VkMemoryRequirements req;vkGetImageMemoryRequirements(d,img,&req);
  auto mem=allocate(req,VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT);OK(vkBindImageMemory(d,img,mem,0));
  VkImageViewCreateInfo vi{VK_STRUCTURE_TYPE_IMAGE_VIEW_CREATE_INFO};
  vi.image=img;vi.viewType=layers>1?VK_IMAGE_VIEW_TYPE_2D_ARRAY:VK_IMAGE_VIEW_TYPE_2D;vi.format=fmt;
  vi.subresourceRange={fmt==VK_FORMAT_D32_SFLOAT?VK_IMAGE_ASPECT_DEPTH_BIT:VK_IMAGE_ASPECT_COLOR_BIT,0,levels,0,layers};
  VkImageView view;OK(vkCreateImageView(d,&vi,nullptr,&view));
  release.push_back([=]{vkDestroyImageView(d,view,nullptr);vkDestroyImage(d,img,nullptr);});
  return Image{img,view,fmt};
 };
 VkCommandPoolCreateInfo pi{VK_STRUCTURE_TYPE_COMMAND_POOL_CREATE_INFO};pi.flags=VK_COMMAND_POOL_CREATE_RESET_COMMAND_BUFFER_BIT;
 pi.queueFamilyIndex=family;
 VkCommandPool pool;OK(vkCreateCommandPool(d,&pi,nullptr,&pool));
 VkCommandBufferAllocateInfo ca{VK_STRUCTURE_TYPE_COMMAND_BUFFER_ALLOCATE_INFO,nullptr,pool,VK_COMMAND_BUFFER_LEVEL_PRIMARY,1};
 VkCommandBuffer cmd;OK(vkAllocateCommandBuffers(d,&ca,&cmd));
 auto start=[&](){VkCommandBufferBeginInfo cb{VK_STRUCTURE_TYPE_COMMAND_BUFFER_BEGIN_INFO};OK(vkBeginCommandBuffer(cmd,&cb));};
 auto submit=[&](const char* label){
  OK(vkEndCommandBuffer(cmd));printf("submit %s\n",label);
  VkFenceCreateInfo fi{VK_STRUCTURE_TYPE_FENCE_CREATE_INFO};VkFence f;OK(vkCreateFence(d,&fi,nullptr,&f));
  VkSubmitInfo si{VK_STRUCTURE_TYPE_SUBMIT_INFO};si.commandBufferCount=1;si.pCommandBuffers=&cmd;
  OK(vkQueueSubmit(q,1,&si,f));OK(vkWaitForFences(d,1,&f,VK_TRUE,15000000000ULL));
  vkDestroyFence(d,f,nullptr);printf("complete %s\n",label);
 };
#ifndef SCALE
#define SCALE 1
#endif
 const uint32_t W=1920*SCALE,H=1080*SCALE,SH=4096;
 const auto rgba=VK_FORMAT_R8G8B8A8_UNORM;
 uint32_t layers=0;ifstream("layers")>>layers;assert(layers>0 && layers<=256);
 auto tex=image(1024,1024,rgba,VK_IMAGE_USAGE_TRANSFER_DST_BIT|VK_IMAGE_USAGE_SAMPLED_BIT,layers,11);
#ifndef COMPUTE
 const auto depth=VK_FORMAT_D32_SFLOAT;
 auto shadow=image(SH,SH,depth,VK_IMAGE_USAGE_DEPTH_STENCIL_ATTACHMENT_BIT|VK_IMAGE_USAGE_SAMPLED_BIT);
 auto z=image(W,H,depth,VK_IMAGE_USAGE_DEPTH_STENCIL_ATTACHMENT_BIT);
 auto color=image(W,H,rgba,VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT|VK_IMAGE_USAGE_TRANSFER_SRC_BIT);
#endif
 auto upload=buffer("atlas",VK_BUFFER_USAGE_TRANSFER_SRC_BIT);
 auto verts=buffer("verts",VK_BUFFER_USAGE_VERTEX_BUFFER_BIT),inst=buffer("instances",VK_BUFFER_USAGE_VERTEX_BUFFER_BIT);
 auto read=buffer(nullptr,VK_BUFFER_USAGE_TRANSFER_DST_BIT,W*H*4);
 vector<VkDrawIndirectCommand> draws;VkDrawIndirectCommand range;
 ifstream list("draws",ios::binary);
 while(list.read((char*)&range,sizeof(range))){
  assert((range.firstVertex+range.vertexCount)*36ull<=verts.size && (range.firstInstance+range.instanceCount)*32ull<=inst.size);
  draws.push_back(range);
 }
 assert(!draws.empty());
 start();
 VkImageMemoryBarrier ib{VK_STRUCTURE_TYPE_IMAGE_MEMORY_BARRIER};
 ib.srcQueueFamilyIndex=ib.dstQueueFamilyIndex=VK_QUEUE_FAMILY_IGNORED;
 ib.image=tex.id;ib.subresourceRange={VK_IMAGE_ASPECT_COLOR_BIT,0,11,0,layers};
 ib.newLayout=VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL;ib.dstAccessMask=VK_ACCESS_TRANSFER_WRITE_BIT;
 vkCmdPipelineBarrier(cmd,VK_PIPELINE_STAGE_TOP_OF_PIPE_BIT,VK_PIPELINE_STAGE_TRANSFER_BIT,0,0,nullptr,0,nullptr,1,&ib);
 vector<VkBufferImageCopy> regions;size_t off=0;
 for(uint32_t l=0;l<layers;l++)for(uint32_t m=0;m<11;m++){
  uint32_t side=1024>>m;
  VkBufferImageCopy r{};r.bufferOffset=off;r.imageSubresource={VK_IMAGE_ASPECT_COLOR_BIT,m,l,1};r.imageExtent={side,side,1};
  off+=side*side*4;regions.push_back(r);
 }
 assert(off==upload.size);
 vkCmdCopyBufferToImage(cmd,upload.id,tex.id,ib.newLayout,regions.size(),regions.data());
 ib.oldLayout=ib.newLayout;ib.newLayout=VK_IMAGE_LAYOUT_SHADER_READ_ONLY_OPTIMAL;
 ib.srcAccessMask=VK_ACCESS_TRANSFER_WRITE_BIT;ib.dstAccessMask=VK_ACCESS_SHADER_READ_BIT;
 vkCmdPipelineBarrier(cmd,VK_PIPELINE_STAGE_TRANSFER_BIT,VK_PIPELINE_STAGE_ALL_COMMANDS_BIT,0,0,nullptr,0,nullptr,1,&ib);
 submit("atlas");
#ifdef COMPUTE
#include "compute.inl"
#else

 VkDescriptorSetLayoutBinding bindings[2]{};
 for(uint32_t j=0;j<2;j++)bindings[j]={j,VK_DESCRIPTOR_TYPE_COMBINED_IMAGE_SAMPLER,1,VK_SHADER_STAGE_FRAGMENT_BIT,nullptr};
 VkDescriptorSetLayoutCreateInfo dl{VK_STRUCTURE_TYPE_DESCRIPTOR_SET_LAYOUT_CREATE_INFO,nullptr,0,2,bindings};
 VkDescriptorSetLayout layout;OK(vkCreateDescriptorSetLayout(d,&dl,nullptr,&layout));
 VkDescriptorPoolSize cap{VK_DESCRIPTOR_TYPE_COMBINED_IMAGE_SAMPLER,2};
 VkDescriptorPoolCreateInfo pc{VK_STRUCTURE_TYPE_DESCRIPTOR_POOL_CREATE_INFO,nullptr,0,1,1,&cap};
 VkDescriptorPool dp;OK(vkCreateDescriptorPool(d,&pc,nullptr,&dp));
 VkDescriptorSetAllocateInfo sa{VK_STRUCTURE_TYPE_DESCRIPTOR_SET_ALLOCATE_INFO,nullptr,dp,1,&layout};
 VkDescriptorSet ds;OK(vkAllocateDescriptorSets(d,&sa,&ds));
 VkPushConstantRange push{VK_SHADER_STAGE_VERTEX_BIT|VK_SHADER_STAGE_FRAGMENT_BIT,0,sizeof(Camera)};
 VkPipelineLayoutCreateInfo li{VK_STRUCTURE_TYPE_PIPELINE_LAYOUT_CREATE_INFO,nullptr,0,1,&layout,1,&push};
 VkPipelineLayout pl;OK(vkCreatePipelineLayout(d,&li,nullptr,&pl));
 VkSampler samplers[2];
 for(uint32_t j=0;j<2;j++){
  VkSamplerCreateInfo sc{VK_STRUCTURE_TYPE_SAMPLER_CREATE_INFO};sc.magFilter=sc.minFilter=VK_FILTER_LINEAR;
  sc.mipmapMode=VK_SAMPLER_MIPMAP_MODE_LINEAR;sc.maxLod=j?0:10;
  sc.compareEnable=j;sc.compareOp=VK_COMPARE_OP_LESS_OR_EQUAL;
  sc.addressModeU=sc.addressModeV=sc.addressModeW=j?VK_SAMPLER_ADDRESS_MODE_CLAMP_TO_EDGE:VK_SAMPLER_ADDRESS_MODE_REPEAT;
  OK(vkCreateSampler(d,&sc,nullptr,&samplers[j]));
  VkDescriptorImageInfo di{samplers[j],j?shadow.view:tex.view,VK_IMAGE_LAYOUT_SHADER_READ_ONLY_OPTIMAL};
  VkWriteDescriptorSet wr{VK_STRUCTURE_TYPE_WRITE_DESCRIPTOR_SET,nullptr,ds,j,0,1,VK_DESCRIPTOR_TYPE_COMBINED_IMAGE_SAMPLER,&di};
  vkUpdateDescriptorSets(d,1,&wr,0,nullptr);
 }
 auto module=[&](const char* file){
  ifstream f(file,ios::binary|ios::ate);assert(f);
  vector<uint32_t> code(size_t(f.tellg())/4);f.seekg(0);f.read((char*)code.data(),code.size()*4);assert(f);
  VkShaderModuleCreateInfo info{VK_STRUCTURE_TYPE_SHADER_MODULE_CREATE_INFO,nullptr,0,code.size()*4,code.data()};
  VkShaderModule m;OK(vkCreateShaderModule(d,&info,nullptr,&m));return m;
 };
 Camera cam{0,-2.68f,1.64f,0,1,.035f,-.072f,1.32f,-.65f,.62f,.46f,0};
 if(argc==8)cam={float(atof(argv[1])),float(atof(argv[2])),float(atof(argv[3])),0,1,float(atof(argv[4])),float(atof(argv[5])),float(atof(argv[6])),-.65f,.62f,.46f,0};
 for(bool sun:{true,false}){
  cam.pass=sun?1:0;
  uint32_t w=sun?SH:W,h=sun?SH:H;
  VkAttachmentDescription at[2]={{0,depth,VK_SAMPLE_COUNT_1_BIT,VK_ATTACHMENT_LOAD_OP_CLEAR,VK_ATTACHMENT_STORE_OP_STORE,VK_ATTACHMENT_LOAD_OP_DONT_CARE,VK_ATTACHMENT_STORE_OP_DONT_CARE,VK_IMAGE_LAYOUT_UNDEFINED,sun?VK_IMAGE_LAYOUT_SHADER_READ_ONLY_OPTIMAL:VK_IMAGE_LAYOUT_DEPTH_STENCIL_ATTACHMENT_OPTIMAL},
    {0,rgba,VK_SAMPLE_COUNT_1_BIT,VK_ATTACHMENT_LOAD_OP_CLEAR,VK_ATTACHMENT_STORE_OP_STORE,VK_ATTACHMENT_LOAD_OP_DONT_CARE,VK_ATTACHMENT_STORE_OP_DONT_CARE,VK_IMAGE_LAYOUT_UNDEFINED,VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL}};
  VkAttachmentReference cr{1,VK_IMAGE_LAYOUT_COLOR_ATTACHMENT_OPTIMAL},dr{0,VK_IMAGE_LAYOUT_DEPTH_STENCIL_ATTACHMENT_OPTIMAL};
  VkSubpassDescription sub{};sub.pDepthStencilAttachment=&dr;sub.colorAttachmentCount=sun?0:1;sub.pColorAttachments=&cr;
  VkSubpassDependency dep{0,VK_SUBPASS_EXTERNAL,VK_PIPELINE_STAGE_EARLY_FRAGMENT_TESTS_BIT|VK_PIPELINE_STAGE_LATE_FRAGMENT_TESTS_BIT|VK_PIPELINE_STAGE_COLOR_ATTACHMENT_OUTPUT_BIT,
   VK_PIPELINE_STAGE_FRAGMENT_SHADER_BIT|VK_PIPELINE_STAGE_TRANSFER_BIT,VK_ACCESS_COLOR_ATTACHMENT_WRITE_BIT|VK_ACCESS_DEPTH_STENCIL_ATTACHMENT_WRITE_BIT,VK_ACCESS_SHADER_READ_BIT|VK_ACCESS_TRANSFER_READ_BIT,0};
  VkRenderPassCreateInfo rp{VK_STRUCTURE_TYPE_RENDER_PASS_CREATE_INFO,nullptr,0,sun?1u:2u,at,1,&sub,1,&dep};
  VkRenderPass pass;OK(vkCreateRenderPass(d,&rp,nullptr,&pass));
  VkImageView views[]={sun?shadow.view:z.view,color.view};
  VkFramebufferCreateInfo fb{VK_STRUCTURE_TYPE_FRAMEBUFFER_CREATE_INFO,nullptr,0,pass,rp.attachmentCount,views,w,h,1};
  VkFramebuffer frame;OK(vkCreateFramebuffer(d,&fb,nullptr,&frame));
  VkPipelineShaderStageCreateInfo stages[2]{};
  for(int k=0;k<2;k++){
   auto &s=stages[k];s.sType=VK_STRUCTURE_TYPE_PIPELINE_SHADER_STAGE_CREATE_INFO;
   s.pName="main";s.stage=k?VK_SHADER_STAGE_FRAGMENT_BIT:VK_SHADER_STAGE_VERTEX_BIT;
   s.module=module(k?(sun?"depth.frag.spv":"field.frag.spv"):"field.vert.spv");
  }
  VkVertexInputBindingDescription vb[]={{0,36,VK_VERTEX_INPUT_RATE_VERTEX},{1,32,VK_VERTEX_INPUT_RATE_INSTANCE}};
  const auto xyz=VK_FORMAT_R32G32B32_SFLOAT,xyzw=VK_FORMAT_R32G32B32A32_SFLOAT;
  VkVertexInputAttributeDescription va[]={{0,0,xyz,0},{1,0,xyz,12},{2,0,xyz,24},{3,1,xyzw,0},{4,1,xyzw,16}};
  VkPipelineVertexInputStateCreateInfo vs{VK_STRUCTURE_TYPE_PIPELINE_VERTEX_INPUT_STATE_CREATE_INFO,nullptr,0,2,vb,5,va};
  VkPipelineInputAssemblyStateCreateInfo ia{VK_STRUCTURE_TYPE_PIPELINE_INPUT_ASSEMBLY_STATE_CREATE_INFO};
  ia.topology=VK_PRIMITIVE_TOPOLOGY_TRIANGLE_LIST;
  VkViewport vp{0,0,float(w),float(h),0,1};VkRect2D rect{{0,0},{w,h}};
  VkPipelineViewportStateCreateInfo viewport{VK_STRUCTURE_TYPE_PIPELINE_VIEWPORT_STATE_CREATE_INFO,nullptr,0,1,&vp,1,&rect};
  VkPipelineRasterizationStateCreateInfo rs{VK_STRUCTURE_TYPE_PIPELINE_RASTERIZATION_STATE_CREATE_INFO};rs.lineWidth=1;
  VkPipelineMultisampleStateCreateInfo ms{VK_STRUCTURE_TYPE_PIPELINE_MULTISAMPLE_STATE_CREATE_INFO};ms.rasterizationSamples=VK_SAMPLE_COUNT_1_BIT;
  VkPipelineDepthStencilStateCreateInfo zs{VK_STRUCTURE_TYPE_PIPELINE_DEPTH_STENCIL_STATE_CREATE_INFO};
  zs.depthTestEnable=zs.depthWriteEnable=1;zs.depthCompareOp=VK_COMPARE_OP_LESS;
  VkPipelineColorBlendAttachmentState caa{};caa.colorWriteMask=15;
  VkPipelineColorBlendStateCreateInfo blend{VK_STRUCTURE_TYPE_PIPELINE_COLOR_BLEND_STATE_CREATE_INFO};blend.attachmentCount=sub.colorAttachmentCount;blend.pAttachments=&caa;
  VkGraphicsPipelineCreateInfo gi{VK_STRUCTURE_TYPE_GRAPHICS_PIPELINE_CREATE_INFO};gi.stageCount=2;gi.pStages=stages;
  gi.pVertexInputState=&vs;gi.pInputAssemblyState=&ia;gi.pViewportState=&viewport;gi.pRasterizationState=&rs;
  gi.pMultisampleState=&ms;gi.pColorBlendState=&blend;gi.pDepthStencilState=&zs;gi.layout=pl;gi.renderPass=pass;
  VkPipeline pipe;OK(vkCreateGraphicsPipelines(d,VK_NULL_HANDLE,1,&gi,nullptr,&pipe));
  VkRenderPass keep;
  for(uint32_t k=0;k<rp.attachmentCount;k++){
   at[k].loadOp=VK_ATTACHMENT_LOAD_OP_LOAD;
   at[k].initialLayout=at[k].finalLayout;
  }
  OK(vkCreateRenderPass(d,&rp,nullptr,&keep));
  vector<VkDrawIndirectCommand> parts;
  const uint32_t chunk=getenv("BATCH")?max(3,atoi(getenv("BATCH"))/3*3):90000000;
  for(auto draw:draws){
   uint32_t num=max(1u,chunk/draw.vertexCount);
   for(uint32_t m=0;m<draw.instanceCount;m+=num)
    for(uint32_t v=0;v<draw.vertexCount;v+=chunk)
     parts.push_back({min(chunk,draw.vertexCount-v),min(num,draw.instanceCount-m),draw.firstVertex+v,draw.firstInstance+m});
  }
  for(size_t part=0;part<parts.size();){
  start();
  if(part){
   VkMemoryBarrier sync{VK_STRUCTURE_TYPE_MEMORY_BARRIER,nullptr,VK_ACCESS_MEMORY_WRITE_BIT,VK_ACCESS_MEMORY_READ_BIT|VK_ACCESS_MEMORY_WRITE_BIT};
   vkCmdPipelineBarrier(cmd,VK_PIPELINE_STAGE_ALL_COMMANDS_BIT,VK_PIPELINE_STAGE_ALL_COMMANDS_BIT,0,1,&sync,0,nullptr,0,nullptr);
  }
  VkClearValue clears[2]{};clears[0].depthStencil.depth=1;clears[1].color={{.77f,.85f,.91f,1}};
  VkRenderPassBeginInfo begin{VK_STRUCTURE_TYPE_RENDER_PASS_BEGIN_INFO,nullptr,part?keep:pass,frame,rect,rp.attachmentCount,clears};
  vkCmdBeginRenderPass(cmd,&begin,VK_SUBPASS_CONTENTS_INLINE);
  vkCmdBindPipeline(cmd,VK_PIPELINE_BIND_POINT_GRAPHICS,pipe);
  vkCmdBindDescriptorSets(cmd,VK_PIPELINE_BIND_POINT_GRAPHICS,pl,0,1,&ds,0,nullptr);
  vkCmdPushConstants(cmd,pl,push.stageFlags,0,sizeof(cam),&cam);
  VkBuffer buffers[]={verts.id,inst.id};VkDeviceSize offsets[]={0,0};
  vkCmdBindVertexBuffers(cmd,0,2,buffers,offsets);
  if(part%100==0)printf("batch %zu/%zu\n",part,parts.size());
  do{
   auto draw=parts[part++];
   vkCmdDraw(cmd,draw.vertexCount,draw.instanceCount,draw.firstVertex,draw.firstInstance);
  }while(!getenv("BATCH") && part<parts.size());
  vkCmdEndRenderPass(cmd);
  if(!sun && part==parts.size()){
   VkBufferImageCopy cp{};cp.imageSubresource={VK_IMAGE_ASPECT_COLOR_BIT,0,0,1};cp.imageExtent={W,H,1};
   vkCmdCopyImageToBuffer(cmd,color.id,VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL,read.id,1,&cp);
   VkMemoryBarrier mb{VK_STRUCTURE_TYPE_MEMORY_BARRIER,nullptr,VK_ACCESS_TRANSFER_WRITE_BIT,VK_ACCESS_HOST_READ_BIT};
   vkCmdPipelineBarrier(cmd,VK_PIPELINE_STAGE_TRANSFER_BIT,VK_PIPELINE_STAGE_HOST_BIT,0,1,&mb,0,nullptr,0,nullptr);
  }
  submit(sun?"shadow":"field");
  }
  vkDestroyRenderPass(d,keep,nullptr);
  vkDestroyPipeline(d,pipe,nullptr);
  for(auto &s:stages)vkDestroyShaderModule(d,s.module,nullptr);
  vkDestroyFramebuffer(d,frame,nullptr);vkDestroyRenderPass(d,pass,nullptr);
 }
 ofstream out(argc==8?argv[7]:"out/field.raw",ios::binary);
 out.write((char*)read.ptr,read.size);out.close();assert(out);
 vkDestroyCommandPool(d,pool,nullptr);vkDestroyDescriptorPool(d,dp,nullptr);
 for(auto sampler:samplers)vkDestroySampler(d,sampler,nullptr);
#endif
 vkDestroyPipelineLayout(d,pl,nullptr);vkDestroyDescriptorSetLayout(d,layout,nullptr);
 for(auto it=release.rbegin();it!=release.rend();it++)(*it)();
 vkDestroyDevice(d,nullptr);vkDestroyInstance(i,nullptr);
 puts("done");
}

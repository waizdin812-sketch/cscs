// Draw a red point at the center over a black background without engine assets.
int draw(VkPhysicalDeviceMemoryProperties mp,VkDevice d,VkQueue q,VkCommandPool pool,VkBuffer b,VkDeviceMemory mem){
 const VkFormat fmt=VK_FORMAT_R8G8B8A8_UNORM;
 VkImageCreateInfo ic{VK_STRUCTURE_TYPE_IMAGE_CREATE_INFO};ic.imageType=VK_IMAGE_TYPE_2D;ic.format=fmt;
 ic.extent={31,31,1};ic.mipLevels=ic.arrayLayers=1;ic.samples=VK_SAMPLE_COUNT_1_BIT;
 ic.usage=VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT|VK_IMAGE_USAGE_TRANSFER_SRC_BIT;
 VkImage img;OK(vkCreateImage(d,&ic,nullptr,&img));
 VkMemoryRequirements req;vkGetImageMemoryRequirements(d,img,&req);
 VkMemoryAllocateInfo ma{VK_STRUCTURE_TYPE_MEMORY_ALLOCATE_INFO,nullptr,req.size,(uint32_t)__builtin_ctz(req.memoryTypeBits)};
 VkDeviceMemory vram;OK(vkAllocateMemory(d,&ma,nullptr,&vram));OK(vkBindImageMemory(d,img,vram,0));
 VkImageViewCreateInfo vi{VK_STRUCTURE_TYPE_IMAGE_VIEW_CREATE_INFO};vi.image=img;vi.viewType=VK_IMAGE_VIEW_TYPE_2D;vi.format=fmt;
 vi.subresourceRange={VK_IMAGE_ASPECT_COLOR_BIT,0,1,0,1};
 VkImageView view;OK(vkCreateImageView(d,&vi,nullptr,&view));
 VkAttachmentDescription att{0,fmt,VK_SAMPLE_COUNT_1_BIT,VK_ATTACHMENT_LOAD_OP_CLEAR,VK_ATTACHMENT_STORE_OP_STORE,VK_ATTACHMENT_LOAD_OP_DONT_CARE,VK_ATTACHMENT_STORE_OP_DONT_CARE,VK_IMAGE_LAYOUT_UNDEFINED,VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL};
 VkAttachmentReference ref{0,VK_IMAGE_LAYOUT_COLOR_ATTACHMENT_OPTIMAL};
 VkSubpassDescription sub{};sub.colorAttachmentCount=1;sub.pColorAttachments=&ref;
 VkSubpassDependency dep{0,VK_SUBPASS_EXTERNAL,VK_PIPELINE_STAGE_COLOR_ATTACHMENT_OUTPUT_BIT,VK_PIPELINE_STAGE_TRANSFER_BIT,VK_ACCESS_COLOR_ATTACHMENT_WRITE_BIT,VK_ACCESS_TRANSFER_READ_BIT,0};
 VkRenderPassCreateInfo rp{VK_STRUCTURE_TYPE_RENDER_PASS_CREATE_INFO,nullptr,0,1,&att,1,&sub,1,&dep};
 VkRenderPass pass;OK(vkCreateRenderPass(d,&rp,nullptr,&pass));
 VkFramebufferCreateInfo fb{VK_STRUCTURE_TYPE_FRAMEBUFFER_CREATE_INFO,nullptr,0,pass,1,&view,31,31,1};
 VkFramebuffer frame;OK(vkCreateFramebuffer(d,&fb,nullptr,&frame));
 // SPIR-V 1.0, vertex writes Position=(0,0,0,1), PointSize=1, fragment writes Location 0.
 uint32_t vert[]={0x07230203,0x10000,0,14,0,0x20011,1,0x3000e,0,1,
 0x7000f,0,11,0x6e69616d,0,6,7,0x40047,6,11,0,0x40047,7,11,1,
 0x20013,1,0x30021,2,1,0x30016,3,32,0x40017,4,3,4,0x40020,5,3,4,0x40020,13,3,3,
 0x4003b,5,6,3,0x4003b,13,7,3,0x4002b,3,8,0,0x4002b,3,9,0x3f800000,0x7002c,4,10,8,8,8,9,
 0x50036,1,11,0,2,0x200f8,12,0x3003e,6,10,0x3003e,7,9,0x100fd,0x10038};
 uint32_t frag[]={0x07230203,0x10000,0,13,0,0x20011,1,0x3000e,0,1,
 0x6000f,4,11,0x6e69616d,0,6,0x30010,11,7,0x40047,6,30,0,
 0x20013,1,0x30021,2,1,0x30016,3,32,0x40017,4,3,4,0x40020,5,3,4,
 0x4003b,5,6,3,0x4002b,3,8,0,0x4002b,3,9,0x3f800000,0x7002c,4,10,9,8,8,9,
 0x50036,1,11,0,2,0x200f8,12,0x3003e,6,10,0x100fd,0x10038};
 VkPipelineShaderStageCreateInfo stages[2]{};
 for(int k=0;k<2;k++){
  VkShaderModuleCreateInfo sm{VK_STRUCTURE_TYPE_SHADER_MODULE_CREATE_INFO,nullptr,0,k?sizeof(frag):sizeof(vert),k?frag:vert};
  auto &s=stages[k];s.sType=VK_STRUCTURE_TYPE_PIPELINE_SHADER_STAGE_CREATE_INFO;
  s.pName="main";s.stage=k?VK_SHADER_STAGE_FRAGMENT_BIT:VK_SHADER_STAGE_VERTEX_BIT;
  OK(vkCreateShaderModule(d,&sm,nullptr,&s.module));
 }
 VkPipelineLayoutCreateInfo li{VK_STRUCTURE_TYPE_PIPELINE_LAYOUT_CREATE_INFO};
 VkPipelineLayout layout;OK(vkCreatePipelineLayout(d,&li,nullptr,&layout));
 VkPipelineVertexInputStateCreateInfo vs{VK_STRUCTURE_TYPE_PIPELINE_VERTEX_INPUT_STATE_CREATE_INFO};
 VkPipelineInputAssemblyStateCreateInfo ia{VK_STRUCTURE_TYPE_PIPELINE_INPUT_ASSEMBLY_STATE_CREATE_INFO};
 ia.topology=VK_PRIMITIVE_TOPOLOGY_POINT_LIST;
 VkViewport vp{0,0,31,31,0,1};VkRect2D rect{{0,0},{31,31}};
 VkPipelineViewportStateCreateInfo viewport{VK_STRUCTURE_TYPE_PIPELINE_VIEWPORT_STATE_CREATE_INFO,nullptr,0,1,&vp,1,&rect};
 VkPipelineRasterizationStateCreateInfo rs{VK_STRUCTURE_TYPE_PIPELINE_RASTERIZATION_STATE_CREATE_INFO};rs.lineWidth=1;
 VkPipelineMultisampleStateCreateInfo ms{VK_STRUCTURE_TYPE_PIPELINE_MULTISAMPLE_STATE_CREATE_INFO};ms.rasterizationSamples=VK_SAMPLE_COUNT_1_BIT;
 VkPipelineColorBlendAttachmentState color{};color.colorWriteMask=15;
 VkPipelineColorBlendStateCreateInfo blend{VK_STRUCTURE_TYPE_PIPELINE_COLOR_BLEND_STATE_CREATE_INFO};blend.attachmentCount=1;blend.pAttachments=&color;
 VkGraphicsPipelineCreateInfo gi{VK_STRUCTURE_TYPE_GRAPHICS_PIPELINE_CREATE_INFO};gi.stageCount=2;gi.pStages=stages;
 gi.pVertexInputState=&vs;gi.pInputAssemblyState=&ia;gi.pViewportState=&viewport;gi.pRasterizationState=&rs;
 gi.pMultisampleState=&ms;gi.pColorBlendState=&blend;gi.layout=layout;gi.renderPass=pass;
 VkPipeline pipe;OK(vkCreateGraphicsPipelines(d,VK_NULL_HANDLE,1,&gi,nullptr,&pipe));
 VkCommandBufferAllocateInfo ca{VK_STRUCTURE_TYPE_COMMAND_BUFFER_ALLOCATE_INFO,nullptr,pool,VK_COMMAND_BUFFER_LEVEL_PRIMARY,1};
 VkCommandBuffer cmd;OK(vkAllocateCommandBuffers(d,&ca,&cmd));
 VkCommandBufferBeginInfo cb{VK_STRUCTURE_TYPE_COMMAND_BUFFER_BEGIN_INFO};OK(vkBeginCommandBuffer(cmd,&cb));
 VkClearValue clear{};clear.color.float32[3]=1;
 VkRenderPassBeginInfo begin{VK_STRUCTURE_TYPE_RENDER_PASS_BEGIN_INFO,nullptr,pass,frame,rect,1,&clear};
 vkCmdBeginRenderPass(cmd,&begin,VK_SUBPASS_CONTENTS_INLINE);
 vkCmdBindPipeline(cmd,VK_PIPELINE_BIND_POINT_GRAPHICS,pipe);vkCmdDraw(cmd,1,1,0,0);vkCmdEndRenderPass(cmd);
 VkBufferImageCopy copy{};copy.imageSubresource={VK_IMAGE_ASPECT_COLOR_BIT,0,0,1};copy.imageExtent=ic.extent;
 vkCmdCopyImageToBuffer(cmd,img,VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL,b,1,&copy);
 VkMemoryBarrier mb{VK_STRUCTURE_TYPE_MEMORY_BARRIER,nullptr,VK_ACCESS_TRANSFER_WRITE_BIT,VK_ACCESS_HOST_READ_BIT};
 vkCmdPipelineBarrier(cmd,VK_PIPELINE_STAGE_TRANSFER_BIT,VK_PIPELINE_STAGE_HOST_BIT,0,1,&mb,0,nullptr,0,nullptr);
 OK(vkEndCommandBuffer(cmd));
 VkFenceCreateInfo fi{VK_STRUCTURE_TYPE_FENCE_CREATE_INFO};VkFence f;OK(vkCreateFence(d,&fi,nullptr,&f));
 VkSubmitInfo si{VK_STRUCTURE_TYPE_SUBMIT_INFO};si.commandBufferCount=1;si.pCommandBuffers=&cmd;
 puts("draw submit");OK(vkQueueSubmit(q,1,&si,f));OK(vkWaitForFences(d,1,&f,VK_TRUE,5000000000ULL));
 void* data;OK(vkMapMemory(d,mem,0,4096,0,&data));
 for(int k=0;k<961;k++)if(static_cast<uint32_t*>(data)[k]!=(k==480?0xff0000ffu:0xff000000u))return 6;
 puts("PASS draw 961 pixels");vkUnmapMemory(d,mem);vkDestroyFence(d,f,nullptr);
 vkDestroyPipeline(d,pipe,nullptr);vkDestroyPipelineLayout(d,layout,nullptr);
 for(auto &s:stages)vkDestroyShaderModule(d,s.module,nullptr);
 vkDestroyFramebuffer(d,frame,nullptr);vkDestroyRenderPass(d,pass,nullptr);vkDestroyImageView(d,view,nullptr);
 vkDestroyImage(d,img,nullptr);vkFreeMemory(d,vram,nullptr);return 0;
}
